import os

WRDS_USERNAME = os.environ.get("WRDS_USERNAME", "")

# "wrds" to use real WRDS database, "mock" for demo data
DATA_MODE = os.environ.get("DATA_MODE", "mock" if not WRDS_USERNAME else "wrds")


def get_client():
    if DATA_MODE == "wrds":
        from wrds_mcp_server.data.wrds_client import WRDSClient
        return WRDSClient(WRDS_USERNAME)
    else:
        from wrds_mcp_server.data.mock_client import MockClient
        return MockClient()
