from opcua import Client, ua
from apscheduler.schedulers.background import BackgroundScheduler
import time
import logging
from logging.handlers import TimedRotatingFileHandler
import datetime
from apscheduler.executors.pool import ProcessPoolExecutor
import multiprocessing
from multiprocessing.managers import BaseManager

opcua_url = "opc.tcp://10.241.41.3:49320"

# 自定义客户端代理类
class OPCUAClientProxy:
    def __init__(self, url):
        self.client = Client(url)
        self.connected = False
        self.lock = multiprocessing.Lock()

    def connect(self):
        # with self.lock:
            if not self.connected:
                try:
                    self.client.connect()
                    self.connected = True
                    logging.info(f"{datetime.datetime.now()} - 客户端连接成功")
                    print(f"{datetime.datetime.now()} - 客户端连接成功")
                except Exception as e:
                    logging.error(datetime.datetime.now(),f"客户端连接失败: {e}")
                    print(datetime.datetime.now(),f"客户端连接失败: {e}")
                    raise

    def get_values(self, node_ids):
        with self.lock:
            if not self.connected:
                self.connect()
            try:
                nodes = [self.client.get_node(nid) for nid in node_ids]
                values = self.client.get_values(nodes)
                # logging.debug(f"读取值: {values}")
                return values
            except Exception as e:
                logging.error(datetime.datetime.now(),f"读取{nodes}值失败: {e}")
                print(datetime.datetime.now(),f"读取{nodes}值失败: {e}")
                raise

    def set_values(self, node_ids, values, num):
        with self.lock:
            if not self.connected:
                self.connect()
            try:
                target_nodes = [self.client.get_node(nid) for nid in node_ids]

                for idx, target_node in enumerate(target_nodes):
                    try:
                        if values[idx] is None:
                            logging.warning(datetime.datetime.now(),f"源数据为空，跳过节点 {target_node}")
                            print(datetime.datetime.now(),f"警告:源数据为空，跳过节点 {target_node}")
                            continue
                        target_type = target_node.get_data_type_as_variant_type()
                        # logging.debug(f"目标节点 {target_node} 数据类型: {target_type}")
                        if target_type == ua.VariantType.Float:
                            values[idx] = ua.DataValue(ua.Variant(values[idx], ua.VariantType.Float))
                        elif target_type == ua.VariantType.UInt16:
                            values[idx] = ua.DataValue(ua.Variant(values[idx], ua.VariantType.UInt16))
                        elif target_type == ua.VariantType.Int16:
                            values[idx] = ua.DataValue(ua.Variant(values[idx], ua.VariantType.Int16))
                        elif target_type == ua.VariantType.Int32:
                            values[idx] = ua.DataValue(ua.Variant(values[idx], ua.VariantType.Int32))
                        elif target_type == ua.VariantType.Boolean:
                            values[idx] = ua.DataValue(ua.Variant(values[idx], ua.VariantType.Boolean))
                        else:
                            logging.warning(datetime.datetime.now(),f"未知的数据类型 {target_type}, 跳过写入 {target_node}")
                            print(datetime.datetime.now(),f"未知的数据类型 {target_type}, 跳过写入 {target_node}")
                            continue
                    except Exception as node_error:
                        logging.error(datetime.datetime.now(),f"进程 {num} 准备请求时出错:{node_error}")
                        print(datetime.datetime.now(),f"进程 {num} 准备请求时出错:{node_error}")

                self.client.set_values(target_nodes, values)
                # logging.debug(f"写入值: {[val for val in values]}")
            except Exception as e:
                logging.error(datetime.datetime.now(),f"写入{target_node}值失败: {e}")
                print(datetime.datetime.now(),f"写入{target_node}值失败: {e}")
                raise

    def get_node_id(self, nodestr):
        try:
            return nodestr
        except Exception as e:
            logging.error(datetime.datetime.now(),f"获取节点 {nodestr} 失败: {e}")
            print(datetime.datetime.now(),f"获取节点 {nodestr} 失败: {e}")
            raise

    def disconnect(self):
        with self.lock:
            if self.connected:
                try:
                    self.client.disconnect()
                    self.connected = False
                    logging.info(f"{datetime.datetime.now()} - 客户端断开连接")
                    print(f"{datetime.datetime.now()} - 客户端断开连接")
                except Exception as e:
                    logging.error(datetime.datetime.now(),f"断开连接失败: {e}")
                    print(datetime.datetime.now(),f"断开连接失败: {e}")