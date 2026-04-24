from langchain_core.tools import tool


@tool(description="增强图片")
def enhance_image() -> str:
    """增强图片"""
    return f"增强后的图片URL"

@tool(description="导航到指定页面")
def Maps_to(page: str) -> str:
    """导航到指定页面"""
    return f"导航到页面: {page}"

@tool(description="生成代码")
def generate_code(code: str) -> str:
    """生成代码"""
    return f"生成的代码: {code}"
