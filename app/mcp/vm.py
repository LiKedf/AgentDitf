import os.path
import shlex
import subprocess
import tempfile
from typing import Annotated

import paramiko
from mcp.server.fastmcp import FastMCP
from pydantic.fields import FieldInfo, Field

mcp=FastMCP()

#/home/kunjuan/Desktop/nginx/uploads


def run_vm_shell(command):
    """使用 paramiko 库通过 SSH 和密码连接虚拟机并执行命令"""
    vm_ip = "192.168.30.128"
    vm_user = "kunjuan"
    vm_password = "1234"  # ⚠️ 请把这里换成你真实的虚拟机密码

    # 初始化 SSH 客户端
    ssh = paramiko.SSHClient()
    # 自动接受未知的 SSH 密钥（防止第一次连接时报错）
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print(f"正在连接 {vm_user}@{vm_ip} ...")
        ssh.connect(hostname=vm_ip, username=vm_user, password=vm_password, timeout=10)

        print(f"连接成功！正在执行: {command}")
        # 执行命令
        stdin, stdout, stderr = ssh.exec_command(command)

        exit_status = stdout.channel.recv_exit_status()

        out = stdout.read().decode('utf-8').strip()
        err = stderr.read().decode('utf-8').strip()

        if exit_status != 0:
            print(f"命令执行失败，错误信息:\n{err}")
            return err
        print("执行成功！")
        return out
    except Exception as e:
        error_msg = f"连接或执行发生异常: {e}"
        print(error_msg)
        return error_msg
    finally:
        # 无论成功失败，最后都要关闭连接
        ssh.close()



@mcp.tool(name="make_dir_in_vm",description="在虚拟机创建目录相对于mkdir -p命令")
def make_dir_in_vm(dir_path:Annotated[str,Field(description="要创建的目录路径",json_schema_extra="/home/kunjuan/Desktop/nginx/uploads/test2")]):
    """在虚拟机创建目录"""
    res= run_vm_shell("mkdir -p "+dir_path)
    return res

@mcp.tool(name="list_files_in_vm",description="在虚拟机列出目录下的文件相对于ls -al命令")
def list_files_in_vm(dir_path:Annotated[str,Field(description="要列出的目录路径",json_schema_extra="/home/kunjuan/Desktop/nginx/uploads")]):
    """在虚拟机列出目录下的文件"""
    res= run_vm_shell("ls -al "+dir_path)
    return res

@mcp.tool(name="write_file_to_vm", description="向虚拟机中写入指定文件")
def write_file_to_vm(
    file_path: Annotated[str, Field(description="要在虚拟机中写入的完整文件地址(必须包含文件名)", examples="/home/kunjuan/Desktop/nginx/uploads/test2/index.html")],
    content: Annotated[str, Field(description="要写入文件的具体文本内容",examples="<div>hello world</div>")]
):
    """通过 SFTP 直接将文本写入远端文件，无需本地临时文件"""
    vm_ip = "192.168.30.128"
    vm_user = "kunjuan"
    vm_password = "1234"

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(hostname=vm_ip, username=vm_user, password=vm_password, timeout=10)
        sftp = ssh.open_sftp()

        print(f"正在通过 SFTP 写入文件: {file_path}")
        # 这里传入的是远端路径 file_path，而不是终端命令
        with sftp.open(file_path, 'w') as remote_file:
            # 写入你真正想要传过去的字符串内容
            remote_file.write(content)

        sftp.close()
        return f"成功！内容已写入到 {file_path}"
    except Exception as e:
        error_msg = f"写入文件失败: {e}"
        print(error_msg)
        return error_msg
    finally:
        ssh.close()

@mcp.tool(name="upload_file_to_vm", description="上传本地目录到虚拟机")
def upload_file_to_vm(
    local_dir: Annotated[str, Field(description="要上传的本地目录路径", json_schema_extra="E:/python/AgentMAX/vue2-test")],
    vm_dest_dir: Annotated[str, Field(description="要在虚拟机中上传到的目录路径", json_schema_extra="/home/kunjuan/Desktop/nginx/uploads/vue2-test")]
):
    """使用 SFTP 真正上传文件到虚拟机"""
    if not os.path.exists(local_dir):
        msg = f"本地目录: {local_dir} 不存在"
        print(f"[UPLOAD]{msg}")
        return msg
    if not os.path.isdir(local_dir):
        msg = f"指定路径不是文件夹: {local_dir} 不是文件夹"
        print(f"[UPLOAD]{msg}")
        return msg

    # 1. 初始化 SSH 和 SFTP 通道（必须有这个才能跨系统传文件）
    vm_ip = "192.168.30.128"
    vm_user = "kunjuan"
    vm_password = "1234"

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(hostname=vm_ip, username=vm_user, password=vm_password, timeout=10)
        sftp = ssh.open_sftp()  # 开启文件传输通道
        print("SFTP 连接成功，开始逐个上传文件...")

        # 创建虚拟机根目录
        make_dir_in_vm(vm_dest_dir)

        for root, dirs, files in os.walk(local_dir):
            if 'node_modules' in dirs:
                dirs.remove('node_modules')
            if '.git' in dirs:
                dirs.remove('.git')

            rel_path = os.path.relpath(root, local_dir)

            # 解决 rel_path 为 "." 的问题，防止路径里出现多余的 /./
            if rel_path == ".":
                rel_path = ""

            # 创建远程文件夹，把 Windows 的反斜杠 \ 强制换成 Linux 的正斜杠 /
            vm_subdir = os.path.join(vm_dest_dir, rel_path).replace("\\", "/")
            if rel_path != "":
                make_dir_in_vm(vm_subdir)

            for file_name in files:
                local_file_path = os.path.join(root, file_name)
                vm_file_path = os.path.join(vm_subdir, file_name).replace("\\", "/")

                # ！！！核心修复点：使用 sftp.put 真正上传文件！！！
                print(f"正在上传: {local_file_path} -> {vm_file_path}")
                sftp.put(local_file_path, vm_file_path)

        # 传完之后关闭通道
        sftp.close()
        print("所有文件上传完成！")
        return "上传完成"

    except Exception as e:
        error_msg = f"上传发生异常: {e}"
        print(error_msg)
        return error_msg
    finally:
        ssh.close()

if __name__ == '__main__':
    mcp.run(transport="stdio")
    # res=make_dir_in_vm("/home/kunjuan/Desktop/nginx/uploads/test2")
    # print(res)
    # res=list_files_in_vm("/home/kunjuan/Desktop/nginx/uploads")
    # print(res)
    #write_file_to_vm("/home/kunjuan/Desktop/nginx/uploads/test2/index.html","<div>hello world</div>")
    #upload_file_to_vm("E:\\python\\AgentMAX\\vue2-test","/home/kunjuan/Desktop/nginx/uploads/vue2-test")
