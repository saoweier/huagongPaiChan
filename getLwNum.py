from opcua import Client,ua
from OpcUaClientProxy import OPCUAClientProxy
from collections import Counter
from DBconnect import MSSQL
import opcua_addrs
import logging
from datetime import datetime
import os

opcua_url = "opc.tcp://10.241.41.3:49320"
client = Client(opcua_url)

logging.basicConfig(filename='./getLW.log', 
                    level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

def get_xxh_lw():
    try:
        # 自动重连
        if not client.uaclient._uasocket:
            client.connect()
            logging.warning(f"重新连接到opcua服务器:{opcua_url}")
            print(datetime.now(), "重新连接到opcua服务器:",opcua_url)
        
        # 批量获取opcua数据
        xxh_lw_addrs = opcua_addrs.xxh_lw_addrs
        lw_xxh_nodes = [client.get_node(tag) for tag in xxh_lw_addrs]

        values = client.get_values(lw_xxh_nodes)
        lw_xxh_values = [str(round(value,2)).replace(".","_") for value in values]
        results = dict(sorted(Counter(lw_xxh_values).items()))
        # print(results)
        return results
    except Exception as e:
        logging.error(f"小循环对应炉位数量数据获取失败:{e}")
        print(datetime.now(), "小循环对应炉位数量数据获取失败:",e)

def get_xxh_jrjpz():
    try:
        # 自动重连
        if not client.uaclient._uasocket:
            client.connect()
            logging.warning(f"重新连接到opcua服务器:{opcua_url}")
            print(datetime.now(), "重新连接到opcua服务器:",opcua_url)
        
        # 批量获取opcua数据
        xxh_jrjpz_addrs = opcua_addrs.xxh_jrjpz_addrs
        xxh_jrjpz_nodes = [client.get_node(tag) for tag in xxh_jrjpz_addrs.values()]
        xxh = [tag for tag in xxh_jrjpz_addrs.keys()]
        
        values = client.get_values(xxh_jrjpz_nodes)
        results = {}
        for key, value in zip(xxh, values):
            results[key] = value
        # print(results)
        return results
    except Exception as e:
        logging.error(f"小循环对应浸润剂品种数据获取失败:{e}")
        print(datetime.now(), "小循环对应浸润剂品种数据获取失败:",e)

def get_xxh_dvc():
    try:
        # 自动重连
        if not client.uaclient._uasocket:
            client.connect()
            logging.warning(f"重新连接到opcua服务器:{opcua_url}")
            print(datetime.now(), "重新连接到opcua服务器:",opcua_url)
        
        # 批量获取opcua数据
        xxh_dvc_addrs = opcua_addrs.xxh_dvc_addrs
        xxh_dvc_nodes = [client.get_node(tag) for tag in xxh_dvc_addrs.values()]
        xxh = [tag for tag in xxh_dvc_addrs.keys()]

        values = client.get_values(xxh_dvc_nodes)
        results = {}
        for key, value in zip(xxh, values):
            results[key] = value
        # print(results)
        return results
    except Exception as e:
        logging.error(f"小循环对应浸润剂品种数据获取失败:{e}")
        print(datetime.now(), "小循环对应浸润剂品种数据获取失败:",e)

def get_dvc_jrjpz():
    try:
        # 自动重连
        if not client.uaclient._uasocket:
            client.connect()
            logging.warning(f"重新连接到opcua服务器:{opcua_url}")
            print(datetime.now(), "重新连接到opcua服务器:",opcua_url)
        
        # 批量获取opcua数据
        dvc_jrjpz_addrs = opcua_addrs.dvc_jrjpz_addrs
        dvc_jrjpz_nodes = [client.get_node(tag) for tag in dvc_jrjpz_addrs.values()]
        dvc = [tag for tag in dvc_jrjpz_addrs.keys()]
        
        values = client.get_values(dvc_jrjpz_nodes)
        results = {}
        for key, value in zip(dvc, values):
            results[key] = value
        # print(results)
        return results
    except Exception as e:
        logging.error(f"低位槽浸润剂品种数据获取失败:{e}")
        print(datetime.now(), "低位槽浸润剂品种数据获取失败:",e)


def get_dvc_lw(xxh_lw, xxh_jrj, xxh_dvc, dvc_jrj):
    try:
        dvc_xxh_dict = {}
        dvc_lw_dict = {}
        for xxh,dvc in xxh_dvc.items():
            if dvc == 0:
                continue
            elif dvc in dvc_xxh_dict:
                dvc_xxh_dict[dvc].append(xxh)
            else:
                dvc_xxh_dict[dvc] = [xxh]
        # print(dvc_xxh_dict)
        
        sample_dict = {}
        for key,values in dvc_xxh_dict.items():
            # print("低位槽:", key,"浸润剂品种:", dvc_jrj[str(key)])
            for value in values:
                if value in xxh_lw:
                    try:
                        if dvc_jrj[str(key)] == xxh_jrj[value]:
                            # print("小循环:", value, "浸润剂品种:", xxh_jrj[value], "炉位数量:", xxh_lw[value])
                            if key in dvc_lw_dict:
                                dvc_lw_dict[key] = dvc_lw_dict[key] + xxh_lw[value]
                            else:
                                dvc_lw_dict[key] = xxh_lw[value]
                        else:
                            jrj_name = xxh_jrj[value]
                            if jrj_name in sample_dict:
                                sample_dict[jrj_name] += xxh_lw[value]
                            else:
                                sample_dict[jrj_name] = xxh_lw[value]

                            if '试样' in dvc_lw_dict:
                                dvc_lw_dict['试样'] = dvc_lw_dict['试样'] + xxh_lw[value]
                            else:
                                dvc_lw_dict['试样'] = xxh_lw[value]
                    except Exception as e:
                        logging.error(f"获取数据失败:{e}")
                        print(datetime.now(), "获取数据失败:", e)
                else:
                    logging.warning(f"小循环{value}未使用")
                    print(f"小循环{value}未使用")
                    continue
        
        
        # print(sample_dict)
        # print(dvc_lw_dict)

        sql = ''
        for key, value in dvc_lw_dict.items():
            if key == '试样':
                continue
            else:
                print(f"dvc{key:02d}",dvc_jrj[str(key)],value)
                sql += f"insert into [JRJ_PC].[dbo].[jrj_lw_day] (date, cx, jrj_name, number, dvc) values (convert(nvarchar,getdate(),21), '202', '{dvc_jrj[str(key)]}', '{value}', 'dvc{key:02d}')\n"
        
        for key, value in sample_dict.items():
            print('dvc25',key, value)
            sql += f"insert into [JRJ_PC].[dbo].[jrj_lw_day] (date, cx, jrj_name, number, dvc) values (convert(nvarchar,getdate(),21), '202', '{key}', '{value}', 'dvc25')\n"
            
        # print(sql)
        mssql = MSSQL("JRJPC")
        mssql.ExecNonQuery(sql,"utf8")
        print(datetime.now(), "插入低位槽炉位数据成功")
        logging.info("插入低位槽炉位数据成功")
    except Exception as e:
        logging.error(f"获取低位槽炉位数据失败:{e}")
        print(datetime.now(), "获取低位槽炉位数据失败:", e)



if __name__ == "__main__":
    #   初始化连接
    try:
        client.connect()
        print(opcua_url,"连接成功")
        logging.info(f"{opcua_url},opcua连接成功")
        xxh_lw_num = get_xxh_lw()
        xxh_jrj_pz = get_xxh_jrjpz()
        xxh_dvc_num = get_xxh_dvc()
        dvc_jrj_pz = get_dvc_jrjpz()
        
        get_dvc_lw(xxh_lw_num, xxh_jrj_pz, xxh_dvc_num, dvc_jrj_pz)
        client.disconnect()
        logging.shutdown()
    except Exception as e:
        logging.error(f"{opcua_url},opcua连接失败:", e)
        print(opcua_url,"连接失败,:",e)