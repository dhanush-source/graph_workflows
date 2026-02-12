from langchain_mcp_adapters.client import MultiServerMCPClient

def get_mcp_client(tags:list[str])->MultiServerMCPClient:

    client=MultiServerMCPClient({
        "oneassure":{
            "transport":"streamable_http",
            "url":"http://localhost:8001/mcp",
            "headers":{
                "tags":",".join(tags)
            }
        }
    })

    return client
