"""GitHub API tools for MCP server."""

from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

from mcp_server.config import config


def get_client() -> httpx.Client:
    """Get an HTTP client configured for GitHub API."""
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if config.github.token:
        headers["Authorization"] = f"Bearer {config.github.token}"

    return httpx.Client(
        base_url=config.github.api_base_url,
        headers=headers,
        timeout=30.0,
    )


def register_github_tools(mcp: FastMCP) -> None:
    """Register all GitHub tools with the MCP server."""

    @mcp.tool()
    def list_repos(
        username: str,
        repo_type: str = "all",
        sort: str = "updated",
        per_page: int = 30,
    ) -> list[dict[str, Any]]:
        """List repositories for a GitHub user or organization.

        Args:
            username: GitHub username or organization name
            repo_type: Type of repos to list: all, owner, member (default: all)
            sort: Sort by: created, updated, pushed, full_name (default: updated)
            per_page: Number of repos to return (max 100, default: 30)

        Returns:
            List of repositories with basic information.
        """
        with get_client() as client:
            # Try user endpoint first, fall back to org if it fails
            response = client.get(
                f"/users/{username}/repos",
                params={
                    "type": repo_type,
                    "sort": sort,
                    "per_page": min(per_page, 100),
                },
            )

            if response.status_code == 404:
                # Try organization endpoint
                response = client.get(
                    f"/orgs/{username}/repos",
                    params={
                        "type": repo_type,
                        "sort": sort,
                        "per_page": min(per_page, 100),
                    },
                )

            if response.status_code != 200:
                return [{"error": f"GitHub API error: {response.status_code}", "message": response.text}]

            repos = response.json()
            return [
                {
                    "name": repo["name"],
                    "full_name": repo["full_name"],
                    "description": repo.get("description"),
                    "private": repo["private"],
                    "html_url": repo["html_url"],
                    "language": repo.get("language"),
                    "stars": repo["stargazers_count"],
                    "forks": repo["forks_count"],
                    "updated_at": repo["updated_at"],
                }
                for repo in repos
            ]

    @mcp.tool()
    def get_repo_info(owner: str, repo: str) -> dict[str, Any]:
        """Get detailed information about a specific repository.

        Args:
            owner: Repository owner (username or organization)
            repo: Repository name

        Returns:
            Detailed repository information.
        """
        with get_client() as client:
            response = client.get(f"/repos/{owner}/{repo}")

            if response.status_code != 200:
                return {"error": f"GitHub API error: {response.status_code}", "message": response.text}

            data = response.json()
            return {
                "name": data["name"],
                "full_name": data["full_name"],
                "description": data.get("description"),
                "private": data["private"],
                "html_url": data["html_url"],
                "clone_url": data["clone_url"],
                "language": data.get("language"),
                "stars": data["stargazers_count"],
                "forks": data["forks_count"],
                "watchers": data["watchers_count"],
                "open_issues": data["open_issues_count"],
                "default_branch": data["default_branch"],
                "created_at": data["created_at"],
                "updated_at": data["updated_at"],
                "pushed_at": data["pushed_at"],
                "topics": data.get("topics", []),
                "license": data.get("license", {}).get("name") if data.get("license") else None,
            }

    @mcp.tool()
    def list_commits(
        owner: str,
        repo: str,
        branch: str | None = None,
        per_page: int = 20,
    ) -> list[dict[str, Any]]:
        """List recent commits for a repository.

        Args:
            owner: Repository owner (username or organization)
            repo: Repository name
            branch: Branch name (default: repository's default branch)
            per_page: Number of commits to return (max 100, default: 20)

        Returns:
            List of commits with message, author, and date.
        """
        params: dict[str, Any] = {"per_page": min(per_page, 100)}
        if branch:
            params["sha"] = branch

        with get_client() as client:
            response = client.get(f"/repos/{owner}/{repo}/commits", params=params)

            if response.status_code != 200:
                return [{"error": f"GitHub API error: {response.status_code}", "message": response.text}]

            commits = response.json()
            return [
                {
                    "sha": commit["sha"][:7],
                    "full_sha": commit["sha"],
                    "message": commit["commit"]["message"].split("\n")[0],  # First line only
                    "full_message": commit["commit"]["message"],
                    "author": commit["commit"]["author"]["name"],
                    "author_email": commit["commit"]["author"]["email"],
                    "date": commit["commit"]["author"]["date"],
                    "html_url": commit["html_url"],
                }
                for commit in commits
            ]

    @mcp.tool()
    def get_commit(owner: str, repo: str, sha: str) -> dict[str, Any]:
        """Get detailed information about a specific commit.

        Args:
            owner: Repository owner (username or organization)
            repo: Repository name
            sha: Commit SHA (full or abbreviated)

        Returns:
            Detailed commit information including changed files.
        """
        with get_client() as client:
            response = client.get(f"/repos/{owner}/{repo}/commits/{sha}")

            if response.status_code != 200:
                return {"error": f"GitHub API error: {response.status_code}", "message": response.text}

            data = response.json()
            return {
                "sha": data["sha"],
                "message": data["commit"]["message"],
                "author": {
                    "name": data["commit"]["author"]["name"],
                    "email": data["commit"]["author"]["email"],
                    "date": data["commit"]["author"]["date"],
                },
                "committer": {
                    "name": data["commit"]["committer"]["name"],
                    "email": data["commit"]["committer"]["email"],
                    "date": data["commit"]["committer"]["date"],
                },
                "html_url": data["html_url"],
                "stats": data.get("stats", {}),
                "files": [
                    {
                        "filename": f["filename"],
                        "status": f["status"],
                        "additions": f["additions"],
                        "deletions": f["deletions"],
                        "changes": f["changes"],
                    }
                    for f in data.get("files", [])
                ],
            }

    @mcp.tool()
    def search_code(
        query: str,
        owner: str | None = None,
        repo: str | None = None,
        language: str | None = None,
        per_page: int = 20,
    ) -> list[dict[str, Any]]:
        """Search for code across GitHub repositories.

        Note: Requires authentication (GITHUB_TOKEN) for most searches.

        Args:
            query: Search query (code to search for)
            owner: Limit search to repositories owned by this user/org
            repo: Limit search to a specific repository (format: owner/repo)
            language: Limit to files in this programming language
            per_page: Number of results to return (max 100, default: 20)

        Returns:
            List of matching code snippets with file and repository info.
        """
        # Build the search query
        search_query = query
        if repo:
            search_query += f" repo:{repo}"
        elif owner:
            search_query += f" user:{owner}"
        if language:
            search_query += f" language:{language}"

        with get_client() as client:
            response = client.get(
                "/search/code",
                params={
                    "q": search_query,
                    "per_page": min(per_page, 100),
                },
            )

            if response.status_code == 401:
                return [{"error": "Authentication required. Please set GITHUB_TOKEN."}]

            if response.status_code != 200:
                return [{"error": f"GitHub API error: {response.status_code}", "message": response.text}]

            data = response.json()
            return [
                {
                    "name": item["name"],
                    "path": item["path"],
                    "repository": item["repository"]["full_name"],
                    "html_url": item["html_url"],
                    "score": item["score"],
                }
                for item in data.get("items", [])
            ]
