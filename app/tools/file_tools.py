from langchain_community.agent_toolkits import FileManagementToolkit

toolkit = FileManagementToolkit(root_dir=r"E:\python\AgentMAX\temp")
file_tools=toolkit.get_tools()