from langchain_chroma import Chroma
import os

from langchain_core.documents import Document
from zipp.glob import separate

from app.model.qwen import embedding_model
from app.utile.path_tool import get_abs_path
from app.utile.congfig_handler import chroma_config
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.utile.file_handler import pdf_loader, txt_loader, listdir_with_allowed_type, get_file_md5_hex
from app.utile.logger_handler import logger


class VectorStore:
    def __init__(self):
        self.chroma = Chroma(#向量库初始化
            collection_name=chroma_config["collection_name"],
            persist_directory=chroma_config["prompt_path"],
            embedding_function=embedding_model
        )
        self.spliter=RecursiveCharacterTextSplitter(#分割文本初始化
            chunk_size=chroma_config["chunk_size"],
            chunk_overlap=chroma_config["chunk_overlap"],
            separators=chroma_config["separators"],
            length_function=len,
        )
    def get_retriever(self):#检索器初始化
        return self.chroma.as_retriever(
            search_kwargs={"k":chroma_config["k"]})
    def load_documents(self,path:str):
        """
        从数据文件夹内读取数据文件转为向量库
        要计算文件的md5去重
        :return:
        """
        def check_md5_hex(md5_hex:str):#检查文件是否已处理过
            if not os.path.exists(get_abs_path(chroma_config["md5_path"])):
                #创建文件
                open(get_abs_path(chroma_config["md5_path"]),"w",encoding="utf-8").close()
                return False
            #存在读取文件
            with open(get_abs_path(chroma_config["md5_path"]),"r",encoding="utf-8") as f:
                for line in f.readlines():
                    line = line.strip()
                    if line==md5_hex:
                        return True #处理过
                return False
        def save_md5_hex(md5_hex:str):#添加文件到已处理文件列表
            with open(get_abs_path(chroma_config["md5_path"]),"a",encoding="utf-8") as f:
                f.write(md5_hex+"\n")

        def get_document(read_path:str):#加载文件内容
            if read_path.endswith(".pdf"):
                logger.warning("pdf加载成功")
                return pdf_loader(read_path)
            if read_path.endswith(".txt"):
                logger.warning("txt加载成功")
                return txt_loader(read_path)

            return []

        #获取允许的文件路径
        allowed_files_path:list[str]=listdir_with_allowed_type(
            get_abs_path(path),
            tuple(chroma_config["allow_duplicate_file_type"]),
        )
        for path in allowed_files_path:
            # 获取文件的MD5
            md5_hex=get_file_md5_hex(path)
            if check_md5_hex(md5_hex):
                logger.warning(f"文件{path}已处理过，存在知识库了")
                continue #已处理过
            # 未处理过，添加到知识库
            try:
                documents:list[Document]  = get_document(path)
                if not documents:
                    logger.warning(f"文件{path}没有内容，跳过")
                    continue
                #文本分割
                split_documents:list[Document] = self.spliter.split_documents(documents)
                if not split_documents:
                    logger.warning(f"分割后{path}没有内容，跳过")
                    continue
                #将内容存入知识库
                self.chroma.add_documents(split_documents)

                save_md5_hex(md5_hex)
            except Exception as e:
                logger.warning(f"文件{path}处理失败，错误信息：{e}")

if __name__ == "__main__":
    vector=VectorStore()
    #添加前端开发核心知识库到知识库
    vector.load_documents("prompts")
    retriever=vector.get_retriever()
    results=retriever.invoke("前端开发的核心知识体系")
    for result in results:
        print(result.page_content)
        print(result.metadata)












