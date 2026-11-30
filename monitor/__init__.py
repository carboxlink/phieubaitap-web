"""Ngăn 7 (monitor): Bảo vệ nội dung, Chống cào dữ liệu (Anti-Scraping), Rate Limit & Chấm bài phía Server."""

from monitor.router import router
from monitor.security_shield import SecurityShieldMiddleware, build_security_context

__all__ = ["SecurityShieldMiddleware", "build_security_context", "router"]

