import logging

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from pytest_xlsx.file import (XlsxItem)

from common.yaml_util import read_config
from keywords.keywords import Keywords

EXCLUDE_FIELDS = ["meta", "Step", "Description", "Action", "_BlankField"]

def pytest_xlsx_run_step(item: XlsxItem):
    step = item.current_step
    action_name = step.get("Action")

    logging.info(f"正在执行步骤: {action_name} | 数据: {step}")

    if not hasattr(item, "keyword"):
        driver = item.usefixtures.get("ifeng") or item.usefixtures.get("logined_ifeng")
        if not driver:
            logging.error(f"无法获取驱动")
            raise RuntimeError("无法获取驱动！")
        item.keyword = Keywords(driver)

    kw = item.keyword

    if not hasattr(kw, action_name):
        error_msg = f"关键字类中未找到方法: {action_name}，请检查Excel拼写或代码封装。"
        logging.error(error_msg)
        raise AttributeError(error_msg)

    func_args = [v for k, v in step.items()
                 if k not in EXCLUDE_FIELDS and v is not None]

    try:
        getattr(kw, action_name)(*func_args)
    except Exception as e:
        logging.error(f"步骤 {action_name} 执行失败: {e}")
        raise e

@pytest.fixture(scope="function")
def ifeng():
    capabilities = read_config()["ifeng_cap"]
    driver = webdriver.Remote("http://127.0.0.1:4723",
                              options=UiAutomator2Options().load_capabilities(capabilities))
    yield driver