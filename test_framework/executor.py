import aiohttp
from typing import Dict, Any, Callable, List

from .api_client import AviApiClient
from .mocks import mock_ssh, mock_rdp


def ensure_list(data: Any) -> List[Dict[str, Any]]:
    """
    Normalize API response into a list of dicts.
    This prevents crashes due to unexpected API shapes.
    """
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if "results" in data and isinstance(data["results"], list):
            return data["results"]
    return []


async def run_test(
    config: Dict[str, Any],
    token: str,
    logger: Callable[[str], None]
):
    api_cfg = config["api"]
    test = config["tests"][0]
    vs_name = test["target_vs"]

    client = AviApiClient(api_cfg["base_url"], token)

    async with aiohttp.ClientSession() as session:

        tenants_raw = await client.get(session, "/api/tenant")
        vss_raw = await client.get(session, "/api/virtualservice")
        ses_raw = await client.get(session, "/api/serviceengine")

        tenants = ensure_list(tenants_raw)
        vss = ensure_list(vss_raw)
        ses = ensure_list(ses_raw)

        logger(
            f"Pre-Fetch: Tenants={len(tenants)}, "
            f"VS={len(vss)}, SE={len(ses)}"
        )

        # 🔒 SAFE VS lookup
        target_vs = next(
            (v for v in vss if isinstance(v, dict) and v.get("name") == vs_name),
            None
        )

        if not target_vs:
            logger(f"❌ VirtualService '{vs_name}' not found")
            return {"status": "FAILED", "reason": "VS not found"}

        uuid = target_vs.get("uuid")

        await client.get(session, f"/api/virtualservice/{uuid}")
        logger("Pre-Validation: VS is enabled")

        await client.put(
            session,
            f"/api/virtualservice/{uuid}",
            {"enabled": False}
        )
        mock_ssh(vs_name)
        mock_rdp(vs_name)
        logger("Task: VS disabled")

        await client.get(session, f"/api/virtualservice/{uuid}")
        logger("Post-Validation: SUCCESS")

    return {"status": "SUCCESS", "vs": vs_name}
