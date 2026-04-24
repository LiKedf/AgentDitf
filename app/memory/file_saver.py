import base64
import json
import os
from pathlib import Path
from typing import Optional, Sequence, Any
import pickle,base64
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver, CheckpointTuple, Checkpoint, CheckpointMetadata, \
    ChannelVersions
from langgraph.prebuilt import create_react_agent



class FileSaver(BaseCheckpointSaver[str]):
    def __init__(self, base_path: str="E:/pythonAIMCP/app/code_Agent/checkpoint"):
        super.__init__
        self.base_path = base_path

        os.makedirs(base_path, exist_ok=True)

    #创建文件路径
    def _get_checkpoint_path(self,thread_id:int,checkpoint_id:int):
        dir_path = os.path.join(self.base_path, thread_id)
        os.makedirs(dir_path, exist_ok=True)
        file_path = os.path.join(dir_path, checkpoint_id+".json")
        return file_path

    #序列化方法
    def _serialize_checkpoint(self,data)->str:

        pickled=pickle.dumps(data)
        return base64.b64encode(pickled).decode() #加密

    #反序列
    def _daserialize_data(self,data)->str:

        decode=base64.b64decode(data)
        return pickle.loads(decode)

    #返回给Agent历史对话
    def get_tuple(self, config: RunnableConfig) -> Optional[CheckpointTuple]:
        #找到正确的checkpoint文件路径
        thread_id = config["configurable"]["thread_id"]

        #读取文件内容
        dir_path=os.path.join(self.base_path, thread_id)
        checkpoint_files=list(Path(dir_path).glob("*.json"))
        checkpoint_files.sort(key=lambda x:x.stem,reverse=True)
        latest_checkpoint=checkpoint_files[0]
        checkpoint_id=latest_checkpoint.stem
        checkpoint_files_path=self._get_checkpoint_path(thread_id,checkpoint_id)

        #反序列化
        with open(checkpoint_files_path,"r",encoding="utf-8") as f:
            data=json.load(f)

        checkpoint=self._daserialize_data(data["checkpoint"])
        metadata=self._daserialize_data(data["metadata"])
        #返回checkpoint对象

        return CheckpointTuple(
            config={
                "configurable":{
                    "thread_id":thread_id,
                    "checkpoint_id":checkpoint_id,
                }
            },
            checkpoint=checkpoint,
            metadata=metadata,
        )

    # 存储一个包含配置的元数据
    def put(
        self,
        config: RunnableConfig,
        checkpoint: Checkpoint,
        metadata: CheckpointMetadata,
        new_versions: ChannelVersions,
    ) -> RunnableConfig:

        #生成存储的 JSON 文件路径
        thread_id=config["configurable"]["thread_id"]
        checkpoint_id=checkpoint["id"]
        checkpoint_path = self._get_checkpoint_path(thread_id,checkpoint_id)

        #将Checkpoint进行序列化
        checkpoint_data={
            "checkpoint":self._serialize_checkpoint(checkpoint),
            "metadata":self._serialize_checkpoint(metadata),
        }

        #将Checkpoint存储到文件系统
        with open(checkpoint_path,"w",encoding="utf-8") as f:
            json.dump(checkpoint_data,f,indent=2,ensure_ascii=False)
        #返回结果
        return {
            "configurable":{
                "thread_id":thread_id,
                "checkpoint_id":checkpoint_id,
            }
        }

    def put_writes(
            self,
            config: RunnableConfig,
            writes: Sequence[tuple[str, Any]],
            task_id: str,
            task_path: str = "",
        ) -> None:
        """异步保存 writes"""
        return self.put_writes(config, writes, task_id, task_path)

def get_next_version(self, current: Optional[str], channel: Any) -> str:
    """生成下一个版本号"""
    if current is None:
        current_v = 0
    elif isinstance(current, int):
        current_v = current
    else:
        try:
            current_v = int(str(current).split(".")[0])
        except (ValueError, IndexError):
            current_v = 0

    next_v = current_v + 1
    import random
    next_h = random.random()
    return f"{next_v:032}.{next_h:016}"










