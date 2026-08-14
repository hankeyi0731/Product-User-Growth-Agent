# -*- coding: utf-8 -*-
"""
Agent配置管理模块
管理API Key、模型、Base URL和产品画像的持久化配置
用户可通过 /agent/settings 页面修改配置
"""
import json                   # JSON读写
import os                     # 环境变量
from pathlib import Path      # 路径处理
from copy import deepcopy     # 深拷贝，防止默认配置被修改

# 配置文件路径（项目根目录下）
CONFIG_FILE = Path(__file__).parent.parent / "agent_config.json"

# 默认配置（首次运行时使用）
DEFAULT_CONFIG = {
    "api_key": "",            # 留空则从.env读取DASHSCOPE_API_KEY
    "base_url": "",     # OpenAI兼容端点，留空则从环境变量BASE_URL读取或使用官方默认
    "anthropic_url": "",  # Anthropic兼容端点，留空则从环境变量ANTHROPIC_URL读取或使用官方默认
    "model": "qwen3.5-ocr",   # 当前测试模型（用户可在设置页修改）
    "temperature": 0.7,       # 生成温度
    "max_iterations": 10,     # Agent最大迭代次数
    "products": {},           # 产品画像（初始化时从matcher.py导入）
}


def _load_env():
    """从.env文件加载环境变量（兼容未安装python-dotenv的情况）"""
    env_path = Path(__file__).parent.parent / ".env"  # .env文件路径
    if env_path.exists():                               # 文件存在时
        with open(env_path, encoding="utf-8") as f:    # 打开文件
            for line in f:                              # 逐行读取
                line = line.strip()                     # 去除首尾空白
                if not line or line.startswith("#") or "=" not in line:  # 跳过注释和空行
                    continue
                key, _, val = line.partition("=")       # 分割键值
                os.environ.setdefault(key.strip(), val.strip())  # 写入环境变量（不覆盖已有）


# 模块加载时执行
_load_env()


def _init_default_products():
    """从matcher.py导入默认产品配置（三款App画像）"""
    try:
        from matcher import PRODUCTS                    # 导入现有产品配置
        return deepcopy(PRODUCTS)                        # 返回深拷贝
    except ImportError:                                  # 导入失败
        return {}                                        # 返回空字典


def load_config() -> dict:
    """加载配置文件，不存在则创建默认配置"""
    if CONFIG_FILE.exists():                             # 配置文件已存在
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:  # 打开读取
            config = json.load(f)                        # 解析JSON
        # 确保所有默认字段都存在（兼容旧版本配置）
        for key, val in DEFAULT_CONFIG.items():          # 遍历默认配置
            if key not in config:                        # 字段缺失时
                config[key] = deepcopy(val) if isinstance(val, dict) else val  # 补充默认值
        return config                                    # 返回完整配置
    # 首次运行，创建默认配置文件
    config = deepcopy(DEFAULT_CONFIG)                    # 深拷贝默认配置
    config["products"] = _init_default_products()        # 导入产品画像
    save_config(config)                                  # 保存到文件
    return config                                        # 返回配置


def save_config(config: dict):
    """保存配置到agent_config.json"""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:  # 打开写入
        json.dump(config, f, ensure_ascii=False, indent=2)  # 写入JSON（中文不转义）


def get_api_key() -> str:
    """获取API Key，优先配置文件，其次环境变量DASHSCOPE_API_KEY"""
    config = load_config()                               # 加载配置
    key = config.get("api_key", "")                      # 从配置读取
    if key:                                              # 配置中有值
        return key                                       # 返回配置中的Key
    return os.getenv("DASHSCOPE_API_KEY", "")            # 回退到环境变量


def get_base_url() -> str:
    """获取OpenAI兼容API的Base URL"""
    config = load_config()                               # 加载配置
    return config.get("base_url", DEFAULT_CONFIG["base_url"])  # 返回Base URL


def get_anthropic_url() -> str:
    """获取Anthropic兼容端点URL"""
    config = load_config()                               # 加载配置
    return config.get("anthropic_url", DEFAULT_CONFIG["anthropic_url"])  # 返回URL


def get_model() -> str:
    """获取当前使用的模型名称"""
    config = load_config()                               # 加载配置
    return config.get("model", DEFAULT_CONFIG["model"])  # 返回模型名


def get_temperature() -> float:
    """获取温度参数"""
    config = load_config()                               # 加载配置
    return config.get("temperature", DEFAULT_CONFIG["temperature"])  # 返回温度


def get_max_iterations() -> int:
    """获取Agent最大迭代次数"""
    config = load_config()                               # 加载配置
    return config.get("max_iterations", DEFAULT_CONFIG["max_iterations"])  # 返回迭代上限


def get_products() -> dict:
    """获取所有产品配置，并同步到matcher.PRODUCTS供现有代码使用"""
    config = load_config()                               # 加载配置
    products = config.get("products", {})                # 获取产品字典
    if not products:                                     # 产品为空时
        products = _init_default_products()              # 重新导入默认产品
        config["products"] = products                    # 写入配置
        save_config(config)                              # 保存
    # 同步到matcher.PRODUCTS，让现有代码（crawler/copywriter等）也能使用新产品
    try:
        import matcher                                   # 导入matcher模块
        for pid, pinfo in products.items():              # 遍历所有产品
            matcher.PRODUCTS[pid] = pinfo                # 同步到全局PRODUCTS
    except ImportError:                                  # 导入失败时忽略
        pass
    return products                                      # 返回产品字典


def get_product(product_id: str) -> dict:
    """获取单个产品配置"""
    products = get_products()                            # 获取所有产品
    return products.get(product_id, {})                  # 返回指定产品


def add_product(product_id: str, product_info: dict):
    """添加新产品到配置"""
    config = load_config()                               # 加载配置
    config.setdefault("products", {})[product_id] = product_info  # 添加产品
    save_config(config)                                  # 保存配置
    # 同步到matcher.PRODUCTS
    try:
        import matcher                                   # 导入matcher
        matcher.PRODUCTS[product_id] = product_info      # 同步
    except ImportError:                                  # 忽略错误
        pass


def update_product(product_id: str, product_info: dict):
    """更新产品信息（等同于add_product）"""
    add_product(product_id, product_info)                # 调用add_product


def delete_product(product_id: str):
    """从配置中删除产品"""
    config = load_config()                               # 加载配置
    if "products" in config and product_id in config["products"]:  # 产品存在
        del config["products"][product_id]               # 删除产品
        save_config(config)                              # 保存配置
        # 同步删除matcher.PRODUCTS中的对应项
        try:
            import matcher                               # 导入matcher
            if product_id in matcher.PRODUCTS:           # 存在时
                del matcher.PRODUCTS[product_id]         # 删除
        except ImportError:                              # 忽略错误
            pass


def update_api_config(api_key: str = None, model: str = None,
                      base_url: str = None, temperature: float = None,
                      anthropic_url: str = None):
    """更新API相关配置（模型、密钥、端点等）"""
    config = load_config()                               # 加载配置
    if api_key is not None:                              # 传入api_key时
        config["api_key"] = api_key                      # 更新
    if model is not None:                                # 传入model时
        config["model"] = model                          # 更新
    if base_url is not None:                             # 传入base_url时
        config["base_url"] = base_url                    # 更新
    if temperature is not None:                          # 传入temperature时
        config["temperature"] = temperature              # 更新
    if anthropic_url is not None:                        # 传入anthropic_url时
        config["anthropic_url"] = anthropic_url          # 更新
    save_config(config)                                  # 保存配置


def get_config_summary() -> dict:
    """获取配置摘要（用于前端展示，API Key做脱敏处理）"""
    config = load_config()                               # 加载配置
    api_key = config.get("api_key", "") or os.getenv("DASHSCOPE_API_KEY", "")  # 获取Key
    # 脱敏：只显示前8位和后4位
    masked_key = api_key[:8] + "****" + api_key[-4:] if len(api_key) > 12 else "****"
    return {
        "api_key_masked": masked_key,                    # 脱敏Key
        "api_key_configured": bool(api_key),             # 是否已配置
        "base_url": config.get("base_url", ""),          # Base URL
        "anthropic_url": config.get("anthropic_url", ""),  # Anthropic URL
        "model": config.get("model", ""),                # 模型名
        "temperature": config.get("temperature", 0.7),   # 温度
        "max_iterations": config.get("max_iterations", 10),  # 最大迭代
        "product_count": len(config.get("products", {})),  # 产品数量
    }
