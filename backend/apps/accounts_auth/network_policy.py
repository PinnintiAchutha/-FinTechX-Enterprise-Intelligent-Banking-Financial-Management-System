"""IP CIDR allowlist policy helper for sensitive staff and admin operations."""
import ipaddress

from apps.common.exceptions import ValidationDomainError


def is_ip_in_allowlist(ip_str: str, allowed_cidrs: list[str]) -> bool:
    """Check whether a client IP matches any configured CIDR network."""
    if not allowed_cidrs:
        return True
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    for cidr in allowed_cidrs:
        net = ipaddress.ip_network(cidr, strict=False)
        if addr in net:
            return True
    return False


def enforce_staff_ip_policy(ip_str: str, allowed_cidrs: list[str]) -> None:
    if not is_ip_in_allowlist(ip_str, allowed_cidrs):
        raise ValidationDomainError(f"Access denied from IP address {ip_str}.")
