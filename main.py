from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
import psutil
import datetime
import platform

@register("helloworld", "YourName", "一个简单的 Hello World 插件", "1.0.0")
class MyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)

    async def initialize(self):
        """可选择实现异步的插件初始化方法，当实例化该插件类之后会自动调用该方法。"""

    @filter.command("top")
    async def top(self, event: AstrMessageEvent):
        """🔧 系统资源监控命令"""
        logger.info("接收到top请求")
        
        # ========== 获取系统信息 ==========
        cpu_percent = psutil.cpu_percent(interval=0.3, percpu=True)
        cpu_avg = sum(cpu_percent) / len(cpu_percent)
        load_avg = psutil.getloadavg()  # 系统1/5/15分钟负载
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        disk = psutil.disk_usage('/')
        boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.datetime.now() - boot_time
        uptime_str = str(uptime).split('.')[0]
        
        from .utils.top_processes import get_processes
        processes = get_processes()
        top_processes = processes[:8]

        # ========== 专业版输出 ==========
        lines = [
            "  ✨ 系统资源监控面板 ✨",
            "-" * 25,
            "",
            "📊 【系统概览】",
            f"• 系统信息: {platform.platform()}",
            f"• 系统运行时间: {uptime_str}",
            f"• 启动时间: {boot_time.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "💻 【CPU 状态】",
            f"• CPU核心数: {len(cpu_percent)}核",
            f"• 当前使用率: {cpu_avg:.1f}%",
            f"• 1分钟负载: {load_avg[0]:.2f}",
            f"• 5分钟负载: {load_avg[1]:.2f}",
            f"• 15分钟负载: {load_avg[2]:.2f}",
            "",
            "💾 【内存状态】",
            f"• 物理内存: {mem.used/1024**3:.1f}GB / {mem.total/1024**3:.1f}GB ({mem.percent:.1f}%)",
            f"• 可用内存: {mem.available/1024**3:.2f} GB",
            f"• 交换分区: {swap.used/1024**3:.1f}GB / {swap.total/1024**3:.1f}GB ({swap.percent:.1f}%)",
            "",
            "💽 【磁盘状态】",
            f"• 根分区: {disk.used/1024**3:.1f}GB / {disk.total/1024**3:.1f}GB ({disk.percent:.1f}%)",
            "",
            "📋 【进程列表】",
            f"• 进程总数: {len(processes)} 个",
            "-" * 25,
            f" {'PID':<6} {'进程名':<15} {'用户':<8} "
            f" {'内存(MB)':>8} {'占比':>6}",
            "-" * 25,
        ]
        
        for p in top_processes:
            lines.append(
                f" {p['pid']:<6} {p['name'][:14]:<15} {p['user'][:6]:<8} "
                f" {p['memory_mb']:>8.1f} {p['memory_percent']:>5.1f}%"
            )
        
        lines.extend([
            "-" * 25,
        ])

        result = '\n'.join(lines)
        yield event.plain_result(result)

    async def terminate(self):
        """可选择实现异步的插件销毁方法，当插件被卸载/停用时会调用。"""
