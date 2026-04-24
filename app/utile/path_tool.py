"""
路径工具
"""
import os

def get_project_root()->str:
    """
    获取工程所在的根目录
    return:字符串根目录
    """
    curr=os.path.abspath(__file__)#获取当前文件的绝对路径
    #获取工程的根目录,先获取所在的文件夹绝对路径
    dir=os.path.dirname(curr)
    #获取工程跟目录
    project_root=os.path.dirname(dir)
    return project_root




def get_abs_path(relative:str)->str:
    """
    传递相对路径 得到绝对路径
    :param relative:
    :return:
    """
    project_root=get_project_root()
    return os.path.join(project_root,relative)

