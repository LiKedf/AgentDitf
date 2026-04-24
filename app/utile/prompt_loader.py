from app.utile.congfig_handler import prompts_conf
from app.utile.path_tool import get_abs_path
from app.utile.logger_handler import logger


def load_system_prompts():#获取系统提示词
    try:
        system_prompt_path = get_abs_path(prompts_conf["round_prompt_path"]) #获取系统提示词路径的绝对路径
    except KeyError as e:
        logger.error(f"[load_system_prompts]在yaml配置项中没有round_prompt_path配置项")
        raise e

    try:
        return open(system_prompt_path, "r", encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_system_prompts]解析系统提示词出错，{str(e)}")
        raise e


def load_rag_prompts(): #获取RAG总结提示词
    try:
        rag_prompt_path = get_abs_path(prompts_conf["rag_summarize_prompt_path"]) #获取RAG总结提示词路径的绝对路径
    except KeyError as e:
        logger.error(f"[load_rag_prompts]在yaml配置项中没有rag_summarize_prompt_path配置项")
        raise e

    try:
        return open(rag_prompt_path, "r", encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_rag_prompts]解析RAG总结提示词出错，{str(e)}")
        raise e



def load_report_prompts(): #获取报告生成提示词
    try:
        report_prompt_path = get_abs_path(prompts_conf["report_prompt_path"]) #获取报告生成提示词路径的绝对路径
    except KeyError as e:
        logger.error(f"[load_report_prompts]在yaml配置项中没有report_prompt_path配置项")
        raise e

    try:
        return open(report_prompt_path, "r", encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_report_prompts]解析报告生成提示词出错，{str(e)}")
        raise e


if __name__ == '__main__':
    print(load_system_prompts())

