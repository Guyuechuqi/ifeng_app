import logging
import os
import time

from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from common.yaml_util import read_config


class Keywords:
    def __init__(self, driver: webdriver.Remote):
        self.driver = driver
        self.timeout = read_config()["common"]["timeout"]
        self.width = driver.get_window_size()["width"]
        self.height = driver.get_window_size()["height"]

    def get_element(self, locate_type, locate_value):
        """
        同意封装元素定位，包含显示等待
        :param locate_type: 定位方式
        :param locate_value: 定位表达式
        :return: element 元素对象
        """
        selector_map = {
            "accessibility": AppiumBy.ACCESSIBILITY_ID, #content_desc
            "id": AppiumBy.ID, # resource_id
            "android_uiautomator": AppiumBy.ANDROID_UIAUTOMATOR,
            "ios_predicate": AppiumBy.IOS_PREDICATE,
            "xpath": AppiumBy.XPATH
        }

        if locate_type not in selector_map:
            logging.error(f"不支持该定位方式：{locate_type}")
            return None

        from selenium.common import TimeoutException
        try:
            logging.info(f"正在定位元素：{locate_type} --> {locate_value}")
            element = WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((selector_map[locate_type], locate_value))
            )
            return element
        except TimeoutException:
            logging.error(f"元素定位超时: [{locate_type} -> {locate_value}]")
            self.save_screenshot("find_element_timeout")
            raise

    def click(self, locate_type, locate_value):
        element = self.get_element(locate_type, locate_value)
        if element:
            element.click()
            logging.info(f"点击元素: {locate_value}")

    def tap(self, x, y):
        self.driver.tap([(x, y)])
        logging.info(f"点击坐标: ({x}, {y})")

    def input_text(self, locate_type, locate_value, text=None):
        element = self.get_element(locate_type, locate_value)
        if element:
            element.clear()
            if text is None:
                logging.info(f"输入空字符串到 {locate_value}")
                return
            element.send_keys(text)
            logging.info(f"输入文本: {text} 到 {locate_value}")

    def clear(self, locate_type, locate_value):
        element = self.get_element(locate_type, locate_value)
        if element:
            element.clear()
            logging.info(f"清空元素: {locate_value}")

    def swipe_up(self, duration = 1000):
        x = self.width * 0.5
        start_y = self.height * 0.75
        end_y = self.height * 0.25
        self.driver.swipe(x, start_y, x, end_y, duration)
        logging.info("执行上滑操作")

    def swipe_down(self, duration = 1000):
        x = self.width * 0.5
        start_y = self.height * 0.25
        end_y = self.height * 0.75
        self.driver.swipe(x, start_y, x, end_y, duration)
        logging.info("执行下滑操作")

    def assert_element_exist(self, locate_type, locate_value):
        try:
            self.get_element(locate_type, locate_value)
            logging.info("断言成功: 元素存在")
            return True
        except:
            logging.error("断言失败: 元素不存在")
            return False

    def assert_element_contains(self, locate_type, locate_value, expected_text):
        element = self.get_element(locate_type, locate_value)
        actual_text = element.text
        if expected_text in actual_text:
            logging.info(f"断言成功: '{actual_text}' 包含 '{expected_text}'")
            return True
        else:
            logging.error(f"断言失败: 预期 '{expected_text}'，实际 '{actual_text}'")
            self.save_screenshot("assert_fail")
            raise AssertionError(f"Expected {expected_text} in {actual_text}")

    def forced_wait(self, timeout = 3):
        time.sleep(timeout)
        logging.info(f"强制等待 {timeout} 秒")

    def save_screenshot(self, name):
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        if not os.path.exists("./reports/screenshots"):
            os.makedirs("./reports/screenshots")
        path = f"./reports/screenshots/{name}_{timestamp}.png"
        self.driver.save_screenshot(path)
        logging.info(f"截图已保存: {path}")

    def close(self):
        self.driver.quit()