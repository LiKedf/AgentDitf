from langchain_community.agent_toolkits import FileManagementToolkit
from pathlib import Path

toolkit = FileManagementToolkit(root_dir=str(Path(__file__).resolve().parents[2]))
file_tools=toolkit.get_tools()
