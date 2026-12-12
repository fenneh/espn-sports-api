"""WNBA API module."""

from __future__ import annotations

from typing import Any

from .base import BaseSport


class WNBA(BaseSport):
    """WNBA API access."""

    SPORT = "basketball"
    LEAGUE = "wnba"

    def draft(self, year: int | None = None) -> dict[str, Any]:
        """Get WNBA draft data.

        Args:
            year: Draft year.

        Returns:
            Draft data.
        """
        params = {"year": year} if year else None
        return self.client.get_core(f"{self._core_endpoint()}/draft", params)

    def transactions(self, limit: int | None = None) -> dict[str, Any]:
        """Get transactions.

        Args:
            limit: Maximum number of results.

        Returns:
            Transaction data.
        """
        params = {"limit": limit} if limit else None
        return self.client.get_core(f"{self._core_endpoint()}/transactions", params)
