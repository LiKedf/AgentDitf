import logging
import re
import time

from bs4 import BeautifulSoup, Comment
from selenium.webdriver.edge.options import Options

import mcp.server
from mcp.server import FastMCP
from selenium.webdriver.chrome.service import Service
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

mcp=FastMCP()

def get_edge_driver():
    service = Service(executable_path="E:\\aaa\\msedgedriver.exe")
    edge_options=Options()
    driver=webdriver.Edge(service=service,options=edge_options)

    print(f"连接成功当前的URL:{driver.current_url}")
    return driver
def open_edge():
    driver=get_edge_driver()
    driver.get("https://www.baidu.com")

    driver.execute_script("window.open('https://www.qq.com','_blank')")
    #获取所以句柄
    all_handles=driver.window_handles
    print(all_handles)

    driver.switch_to.window(all_handles[-1])
    print(driver.current_url)

    time.sleep(3)

    #切换句柄
    driver.switch_to.window(all_handles[0])

    print(driver.current_url)
    time.sleep(5)

# 搜索百度
"""@mcp.tool(description="search query word in baidu")
def search_in_baidu(query:str)->str:
    service=Service(executable_path="E:\\aaa\\msedgedriver.exe")
    driver = webdriver.Edge(service=service)
    driver.get("https://www.baidu.com")
    text_box=WebDriverWait(driver,5).until(
        EC.presence_of_element_located((By.ID, 'chat-textarea'))
    )

    text_box.send_keys(query)
    submit_box = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, 'chat-submit-button'))
    )
    submit_box.click()
    time.sleep(5)
    # 翻页效果
    page_text_list = []
    try:
        for i in range(3):
            if i > 1:
                results = WebDriverWait(driver, 5).until(
                    EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.page-inner_2jZi2>a'))
                )
                results[i - 1].click()
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            #滚动优化
            last_height=driver.execute_script("return document.body.scrollHeight;")
            while True:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                new_height=driver.execute_script("return document.body.scrollHeight;")
                if new_height==last_height:
                    break
                last_height=new_height

            page_content = driver.find_element(By.TAG_NAME, "body")
            print("页面完整内容已获取：", page_content)
            page_text = page_content.text
            
            time.sleep(1)

    except Exception as e:
        # 3. 绝对不要在这里用 print(e)！
        # 将错误写入 stderr，并将错误信息以字符串返回给 Agent
        error_msg = f"Search failed: {str(e)}"
        logging.error(error_msg)
        return ""
    driver.quit()
    print("浏览器已关闭")

    return '\n'.join(page_text_list)
"""

#优化
@mcp.tool(description="search query word in baidu")
def search_in_baidu_html(query:str)->str:
    # service=Service(executable_path="E:\\aaa\\msedgedriver.exe")
    # driver = webdriver.Edge(service=service)
    driver=get_edge_driver()
    driver.get("https://www.baidu.com")
    text_box=WebDriverWait(driver,5).until(
        EC.presence_of_element_located((By.ID, 'chat-textarea'))
    )

    text_box.send_keys(query)
    submit_box = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.ID, 'chat-submit-button'))
    )
    submit_box.click()
    time.sleep(5)
    # 翻页效果
    page_text_list = []
    try:
        for i in range(3):
            if i > 1:
                results = WebDriverWait(driver, 5).until(
                    EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.page-inner_2jZi2>a'))
                )
                results[i - 1].click()
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "content_left"))
            )

            #滚动优化
            last_height=driver.execute_script("return document.body.scrollHeight;")
            while True:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                new_height=driver.execute_script("return document.body.scrollHeight;")
                if new_height==last_height:
                    break
                last_height=new_height

            page_content = driver.find_element(By.ID, "content_left")
            print("页面完整内容已获取：", page_content)
            page_text = page_content.get_attribute("innerHTML")
            page_text_list.append(f"""# 第{i + 1}页{page_text}---""")
            time.sleep(1)

    except Exception as e:
        # 3. 绝对不要在这里用 print(e)！
        # 将错误写入 stderr，并将错误信息以字符串返回给 Agent
        error_msg = f"Search failed: {str(e)}"
        logging.error(error_msg)
        return ""
    driver.quit()
    print("浏览器已关闭")
    html='\n'.join(page_text_list)

    return pretty_html(html)

def pretty_html(html:str)->str:
    #移除指定标签
    soup = BeautifulSoup(html, 'html.parser')

    for tag in soup(["script", "style","link","meta","path","title","symbol"]):
        tag.extract()

    # 移除所有display:none的标签
    display_nono_re = re.compile(r'display\s*:\s*none', re.IGNORECASE)
    for tag in soup.find_all(True):
        style=tag.get('style',"")
        if display_nono_re.search(style):
            tag.extract()
    html=soup.prettify()

    #移除所有注释
    for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()

    #移除无用属性
    for tag in soup.find_all(True):
        if tag.name=="a":
            if "href" in tag.attrs:
                if "javascript" in tag.attrs["href"] or "/"==tag.attrs["href"]:
                    tag.extract()
                else:
                    tag.attrs={"href":tag.attrs["href"]}
            else:
                tag.attrs={}


    return html



if __name__ == "__main__":
    mcp.run(transport="stdio")
    #res=search_in_baidu("广西的天气")
    #print(res) 2412724  2506518
     # res=search_in_baidu_html("广西天气")
     # print(res)
    # print(len(res))
