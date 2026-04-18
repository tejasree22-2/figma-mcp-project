from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
import requests
import os

# Load environment variables from .env
load_dotenv()

# Initialize the MCP server
mcp = FastMCP("figma-api")

# Configuration
FIGMA_TOKEN = os.getenv("FIGMA_TOKEN")
FIGMA_FILE_KEY = os.getenv("FIGMA_FILE_KEY")
BASE_URL = "https://api.figma.com/v1"
headers = {"X-Figma-Token": FIGMA_TOKEN}


# -------------------------------
# 🔹 GET FIGMA FILE INFO
# -------------------------------
@mcp.tool()
def get_file_info():
    """
    Get information about the Figma file - name, pages, last modified
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}",
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            return {
                "file_name": data.get("name"),
                "pages": [page["name"] for page in data.get("document", {}).get("children", [])],
                "last_modified": data.get("lastModified"),
                "version": data.get("version")
            }
        else:
            return {"error": response.json().get("err", "Failed to fetch file")}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET ALL ELEMENTS IN FILE
# -------------------------------
@mcp.tool()
def get_all_elements():
    """
    List every element (frames, shapes, text) in the Figma file
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}",
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            elements = []

            def extract_nodes(node):
                elements.append({
                    "id": node.get("id"),
                    "name": node.get("name"),
                    "type": node.get("type")
                })
                for child in node.get("children", []):
                    extract_nodes(child)

            extract_nodes(data.get("document", {}))
            return {"count": len(elements), "elements": elements}
        else:
            return {"error": "Failed to fetch elements"}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET ELEMENT DETAILS BY ID
# -------------------------------
@mcp.tool()
def get_element_details(node_id: str):
    """
    Get full details (size, colors, position) of a specific element by its node ID
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/nodes",
            headers=headers,
            params={"ids": node_id}
        )
        if response.status_code == 200:
            return response.json().get("nodes", {}).get(node_id, {})
        else:
            return {"error": "Failed to fetch element"}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 EXTRACT ALL TEXT CONTENT
# -------------------------------
@mcp.tool()
def get_all_text():
    """
    Extract all text content from the Figma file
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}",
            headers=headers
        )
        if response.status_code == 200:
            texts = []

            def find_text(node):
                if node.get("type") == "TEXT":
                    texts.append({
                        "name": node.get("name"),
                        "content": node.get("characters"),
                        "id": node.get("id")
                    })
                for child in node.get("children", []):
                    find_text(child)

            find_text(response.json().get("document", {}))
            return {"count": len(texts), "texts": texts}
        else:
            return {"error": "Failed to fetch text"}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 EXPORT ELEMENT AS IMAGE
# -------------------------------
@mcp.tool()
def export_as_image(node_id: str, format: str = "png"):
    """
    Export a specific frame or element as a PNG/JPG/SVG image.
    Returns a URL to the exported image.
    """
    try:
        response = requests.get(
            f"{BASE_URL}/images/{FIGMA_FILE_KEY}",
            headers=headers,
            params={"ids": node_id, "format": format}
        )
        if response.status_code == 200:
            images = response.json().get("images", {})
            return {
                "image_url": images.get(node_id),
                "node_id": node_id,
                "format": format
            }
        else:
            return {"error": "Failed to export image"}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET ALL COMMENTS
# -------------------------------
@mcp.tool()
def get_all_comments():
    """
    Get all comments in the Figma file
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/comments",
            headers=headers
        )
        if response.status_code == 200:
            comments = response.json().get("comments", [])
            return {
                "count": len(comments),
                "comments": [
                    {
                        "id": c["id"],
                        "message": c["message"],
                        "user": c["user"]["handle"]
                    }
                    for c in comments
                ]
            }
        else:
            return {"error": "Failed to fetch comments"}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 ADD A COMMENT
# -------------------------------
@mcp.tool()
def add_comment(message: str, x: int = 100, y: int = 100):
    """
    Add a comment to the Figma file at the specified position.
    """
    try:
        payload = {
            "message": message,
            "client_meta": {"x": x, "y": y}
        }
        response = requests.post(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/comments",
            headers=headers,
            json=payload
        )
        if response.status_code == 200:
            return {
                "status": "success",
                "message": f"Comment added: '{message}' at ({x}, {y})",
                "comment_id": response.json().get("id")
            }
        else:
            return {"error": response.json().get("err", "Failed to add comment")}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET ALL STYLES
# -------------------------------
@mcp.tool()
def get_styles():
    """
    Get all styles (colors, typography, effects) defined in the Figma file
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/styles",
            headers=headers
        )
        if response.status_code == 200:
            styles = response.json().get("meta", {}).get("styles", [])
            return {
                "count": len(styles),
                "styles": [
                    {
                        "id": s.get("key"),
                        "name": s.get("name"),
                        "type": s.get("style_type"),
                        "description": s.get("description", "")
                    }
                    for s in styles
                ]
            }
        else:
            return {"error": response.json().get("err", "Failed to fetch styles")}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET LOCAL VARIABLES & TOKENS
# -------------------------------
@mcp.tool()
def get_variables():
    """
    Get all local design variables and tokens (colors, spacing, etc.) from the Figma file
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/variables/local",
            headers=headers
        )
        if response.status_code == 200:
            data = response.json().get("meta", {})
            variables = data.get("variables", {})
            collections = data.get("variableCollections", {})
            result = []
            for var_id, var in variables.items():
                collection = collections.get(var.get("variableCollectionId"), {})
                result.append({
                    "id": var_id,
                    "name": var.get("name"),
                    "type": var.get("resolvedType"),
                    "collection": collection.get("name", "Unknown"),
                    "values": var.get("valuesByMode", {})
                })
            return {"count": len(result), "variables": result}
        else:
            return {"error": response.json().get("err", "Failed to fetch variables")}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET LAYOUT OF A NODE
# -------------------------------
@mcp.tool()
def get_layout(node_id: str):
    """
    Get layout details (size, position, padding, constraints) of a specific element by node ID
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/nodes",
            headers=headers,
            params={"ids": node_id}
        )
        if response.status_code == 200:
            node = response.json().get("nodes", {}).get(node_id, {}).get("document", {})
            bbox = node.get("absoluteBoundingBox", {})
            return {
                "id": node_id,
                "name": node.get("name"),
                "type": node.get("type"),
                "position": {
                    "x": bbox.get("x"),
                    "y": bbox.get("y")
                },
                "size": {
                    "width": bbox.get("width"),
                    "height": bbox.get("height")
                },
                "constraints": node.get("constraints", {}),
                "padding": {
                    "top": node.get("paddingTop", 0),
                    "right": node.get("paddingRight", 0),
                    "bottom": node.get("paddingBottom", 0),
                    "left": node.get("paddingLeft", 0)
                },
                "layout_mode": node.get("layoutMode", "NONE"),
                "item_spacing": node.get("itemSpacing", 0)
            }
        else:
            return {"error": "Failed to fetch layout"}
    except Exception as e:
        return {"error": str(e)}


# -------------------------------
# 🔹 GET ALL COMPONENTS
# -------------------------------
@mcp.tool()
def get_components():
    """
    Get all components defined in the Figma file
    """
    try:
        response = requests.get(
            f"{BASE_URL}/files/{FIGMA_FILE_KEY}/components",
            headers=headers
        )
        if response.status_code == 200:
            components = response.json().get("meta", {}).get("components", [])
            return {
                "count": len(components),
                "components": [
                    {
                        "id": c.get("key"),
                        "name": c.get("name"),
                        "description": c.get("description", ""),
                        "component_set": c.get("containing_frame", {}).get("name", "")
                    }
                    for c in components
                ]
            }
        else:
            return {"error": response.json().get("err", "Failed to fetch components")}
    except Exception as e:
        return {"error": str(e)}


# Run the MCP server
if __name__ == "__main__":
    mcp.run(transport="stdio")
