from typing import Annotated, Optional, Dict

import pymysql
from mcp.server.fastmcp import FastMCP
from pydantic import Field, BaseModel
from typing import Any
mcp=FastMCP()


class Response(BaseModel):
    success: bool
    database: str
    table: str
    data: Any

MYSQL_CONFIG={
    "host":"192.168.30.128",
    "port":3306,
    "user":"root",
    "password":"root",
    'charset':'utf8mb4'
}
def get_connection(db):
    config = MYSQL_CONFIG.copy()
    if db:
        config['database']=db
    try:
        connection=pymysql.connect(**config)
        return connection

    except Exception as e:
        print(f"连接数据库失败: {str(e)}")
        msg=f"连接数据库失败: {str(e)}"
        raise Exception(msg)

def execute_query(command,database=None,params=None,commit=False):
    connection=get_connection(database)
    if isinstance(connection,pymysql.Connection):
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(command,params)

            res=cursor.fetchall()
            if commit:
                connection.commit()
            return res
    else:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            try:
                cursor.execute(command)
                res=cursor.fetchall()
                return res
            except Exception as e:
                raise e

@mcp.tool(name="mysql_list_databases",description="列出所有数据库")
def mysql_list_databases():
    try:
        command="SHOW databases"
        res=execute_query(command)
        databases=[row['Database'] for row in res]
        return databases
    except Exception as e:
        print(f"查询数据库失败: {str(e)}")
        msg=f"查询数据库失败: {str(e)}"
        raise msg

@mcp.tool(name="mysql_list_tables",description="列出指定数据库的所有表")
def mysql_list_tables(database:Annotated[str,Field(description="要列出表的数据库名称",json_schema_extra="test")]):
    try:
        res=execute_query("SHOW tables",database=database)
        tables=[list(row.values())[0] for row in res]
        return Response(
            success=True,
            database=database,
            table="",
            data=tables

        )
        return tables
    except Exception as e:
        print(f"查询数据库失败: {str(e)}")
        msg=f"查询数据库失败: {str(e)}"
        raise msg

@mcp.tool(name="mysql_describe_tables",description="描述指定数据库的表")
def mysql_describe_tables(database:Annotated[str,Field(description="要描述表的数据库名称",json_schema_extra="test")],table:Annotated[str,Field(description="要描述的表名称",json_schema_extra="user")]):
    try:
        res=execute_query(f"DESCRIBE {table}",database=database)
        print(res)
        return Response(
            success=True,
            database=database,
            table=table,
            data=res

        )
    except Exception as e:
        print(f"查询数据库失败: {str(e)}")
        msg=f"查询数据库失败: {str(e)}"
        raise msg

@mcp.tool(name="mysql_execute_query",description="执行指定数据库的查询语句")
def mysql_execute_query(command:Annotated[str,Field(description="要执行的查询语句",json_schema_extra="SELECT * FROM user where name=%s")],database:Annotated[str,Field(description="要执行查询的数据库名称",json_schema_extra="test")],params:Optional[list]=None):
    try:
        params_tuple=tuple(params) if params else None
        print(params_tuple)
        result=execute_query(command,database=database,params=params_tuple)
        return Response(
            success=True,
            database=database,
            table="",
            data=result

        )
    except Exception as e:
        print(f"执行数据库查询失败: {str(e)}")

@mcp.tool(name="mysql_insert_data",description="向指定数据库的表插入数据")
def mysql_insert_data(database:Annotated[str,Field(description="要插入数据的数据库名称",json_schema_extra="test")],
                      table:Annotated[str,Field(description="要插入数据的表名称",json_schema_extra="user")],
                      data:Annotated[Dict[str,str],Field(description="要插入的数据",json_schema_extra="{\"id\":\"3\",\"name\":\"Muyang\"}")]):
    columns=list(data.keys())
    values=list(data.values())
    placeholders = ', '.join(['%s'] * len(values))
    columns_str = ', '.join(columns)
    command=f"INSERT INTO {table} ({columns_str}) VALUES ({placeholders})"
    print(command)
    result = execute_query(command, database=database,params=values,commit=True)
    return Response(
        success=True,
        database=database,
        table="",
        data=result
    )

@mcp.tool(name="mysql_update_data",description="更新指定数据库的表数据")
def mysql_update_data(database:Annotated[str,Field(description="要更新数据的数据库名称",json_schema_extra="test")],
                      table:Annotated[str,Field(description="要更新数据的表名称",json_schema_extra="user")],
                      data:Annotated[Dict[str,str],Field(description="要更新的数据",json_schema_extra="{\"id\":\"3\",\"name\":\"Muyang\"}")],
                      where:Annotated[Dict[str,str],Field(description="更新的条件条件",json_schema_extra="{\"id\":\"3\"}")]):
    columns=list(data.keys())
    values=list(data.values())
    placeholders =','.join(f"{k}=%s" for k in columns)
    where_clause=" and ".join([f"{k}=%s" for k in where.keys()])
    command=f"UPDATE {table} SET {placeholders} WHERE {where_clause}"
    params=values+list(where.values())
    try:
        result = execute_query(command, database=database,params=params,commit=True)
        return Response(
            success=True,
            database=database,
            table=table,
            data=result
        )
    except Exception as e:
        print(f"更新数据库数据失败: {str(e)}")
        msg=f"更新数据库数据失败: {str(e)}"
        raise msg

@mcp.tool(name="mysql_delete_data",description="删除指定数据库的表数据")
def mysql_delete_data(database:Annotated[str,Field(description="要删除数据的数据库名称",json_schema_extra="test")],
                      table:Annotated[str,Field(description="要删除数据的表名称",json_schema_extra="user")],
                      where:Annotated[Dict[str,str],Field(description="删除的条件条件",json_schema_extra="{\"id\":\"3\"}")]):
    where_clause=" and ".join([f"{k}=%s" for k in where.keys()])
    command=f"DELETE FROM {table} WHERE {where_clause}"
    params=list(where.values())
    try:
        result = execute_query(command, database=database,params=params,commit=True)
        return Response(
            success=True,
            database=database,
            table=table,
            data=result
        )
    except Exception as e:
        print(f"更新数据库数据失败: {str(e)}")
        msg=f"更新数据库数据失败: {str(e)}"
        raise msg

@mcp.tool(name="mysql_create_database",description="创建指定数据库")
def mysql_create_database(database_name:Annotated[str,Field(description="要创建的数据库名称",json_schema_extra="test2")],
                          charset:Annotated[str,Field(description="数据库字符集",json_schema_extra="utf8mb4")]):
    command = f"CREATE DATABASE {database_name} CHARACTER SET {charset}"
    try:
        result = execute_query(command)
        return Response(
            success=True,
            database=database_name,
            table="",
            data=result
        )
    except Exception as e:
        print(f"创建数据库失败: {str(e)}")
        msg=f"创建数据库失败: {str(e)}"
        raise msg


@mcp.tool(name="mysql_create_table",description="创建指定数据库的表")
def mysql_create_table(database_name:Annotated[str,Field(description="要创建表的数据库名称",json_schema_extra="test")],
                       table_name:Annotated[str,Field(description="要创建表的名称",json_schema_extra="user")],
                       table_schema:Annotated[str,Field(description="要创建表的字段",json_schema_extra="id INT PRIMARY KEY AUTO_INCREMENT,name VARCHAR(255)")]):
    command = f"CREATE TABLE {table_name} ({table_schema})"

    try:
        result = execute_query(command, database=database_name)
        return Response(
            success=True,
            database=database_name,
            table=table_name,
            data=result
        )
    except Exception as e:
        print(f"创建表失败: {str(e)}")
        msg=f"创建表失败: {str(e)}"
        raise msg


@mcp.tool(name="mysql_execute_command",description="执行特定的sql语句命令 如变更表结构，增减表字段")
def mysql_execute_command(database_name:str,command:str):
    try:
        result = execute_query(command, database=database_name,commit=True)
        return Response(
            success=True,
            database=database_name,
            table="",
            data=result
        )
    except Exception as e:
        print(f"更新数据库数据失败: {str(e)}")
        msg=f"更新数据库数据失败: {str(e)}"
        raise msg


if __name__=="__main__":
    mcp.run(transport="stdio")
    # connection=mysql_list_databases()
    # print(mysql_list_tables("test"))
    #print(mysql_describe_tables("test","user"))
    # res=mysql_execute_query('SELECT * FROM user where name=%s ',database="test",params=["kuanjuan"])
    # print(res)
    # resource=mysql_insert_data("test","user",{"id":"3","name":"Muyang"})
    # print(resource)
    #resource=mysql_update_data("test","user",{"name":"暴龙战士"},{"id":"3"})
    #resource = mysql_delete_data("test", "user", {"id": "3"})
    #mysql_create_database("test2")

