"""
GPU Monitor - ติดตาม GPU metrics แบบ real-time
"""

import torch
import time
import threading
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import logging

logger = logging.getLogger('OCR.GPUMonitor')

@dataclass
class GPUMetrics:
    """GPU metrics ณ เวลาหนึ่ง"""
    timestamp: datetime
    utilization_percent: float
    memory_used_gb: float
    memory_total_gb: float
    temperature_celsius: float
    power_watts: float = 0.0
    fan_speed_percent: float = 0.0


class GPUMonitor:
    """ติดตาม GPU metrics"""
    
    def __init__(self, interval_seconds: float = 1.0):
        """
        Initialize GPUMonitor
        
        Args:
            interval_seconds: ช่วงเวลาในการเก็บ metrics (วินาที)
        """
        self.interval = interval_seconds
        self.is_monitoring = False
        self.metrics_history: List[GPUMetrics] = []
        self.monitor_thread: Optional[threading.Thread] = None
        
        # ตรวจสอบว่ามี GPU หรือไม่
        self.has_gpu = torch.cuda.is_available()
        
        if self.has_gpu:
            try:
                import pynvml
                pynvml.nvmlInit()
                self.handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                self.use_pynvml = True
                logger.info("GPU monitoring initialized with pynvml")
            except:
                self.use_pynvml = False
                logger.warning("pynvml not available, using basic PyTorch monitoring")
        else:
            self.use_pynvml = False
            logger.warning("No GPU detected")
    
    def get_current_metrics(self) -> Optional[GPUMetrics]:
        """
        ดึง metrics ปัจจุบัน
        
        Returns:
            GPUMetrics object หรือ None ถ้าไม่มี GPU
        """
        if not self.has_gpu:
            return None
        
        try:
            # Memory usage
            memory_used = torch.cuda.memory_allocated() / (1024**3)
            memory_total = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            
            # Utilization and temperature
            if self.use_pynvml:
                import pynvml
                
                # GPU utilization
                util = pynvml.nvmlDeviceGetUtilizationRates(self.handle)
                utilization = util.gpu
                
                # Temperature
                temp = pynvml.nvmlDeviceGetTemperature(self.handle, pynvml.NVML_TEMPERATURE_GPU)
                
                # Power
                try:
                    power = pynvml.nvmlDeviceGetPowerUsage(self.handle) / 1000.0  # mW to W
                except:
                    power = 0.0
                
                # Fan speed
                try:
                    fan = pynvml.nvmlDeviceGetFanSpeed(self.handle)
                except:
                    fan = 0.0
            else:
                # Fallback to basic metrics
                utilization = 0.0
                temp = 0.0
                power = 0.0
                fan = 0.0
            
            metrics = GPUMetrics(
                timestamp=datetime.now(),
                utilization_percent=utilization,
                memory_used_gb=memory_used,
                memory_total_gb=memory_total,
                temperature_celsius=temp,
                power_watts=power,
                fan_speed_percent=fan
            )
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get GPU metrics: {e}")
            return None
    
    def start_monitoring(self):
        """เริ่มติดตาม GPU แบบ background"""
        if not self.has_gpu:
            logger.warning("Cannot start monitoring: No GPU detected")
            return
        
        if self.is_monitoring:
            logger.warning("Monitoring already started")
            return
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("GPU monitoring started")
    
    def stop_monitoring(self):
        """หยุดติดตาม GPU"""
        if not self.is_monitoring:
            return
        
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5.0)
        logger.info("GPU monitoring stopped")
    
    def _monitor_loop(self):
        """Loop สำหรับเก็บ metrics"""
        while self.is_monitoring:
            metrics = self.get_current_metrics()
            if metrics:
                self.metrics_history.append(metrics)
                
                # เก็บแค่ 1000 ตัวล่าสุด
                if len(self.metrics_history) > 1000:
                    self.metrics_history = self.metrics_history[-1000:]
            
            time.sleep(self.interval)
    
    def get_metrics_history(self, last_n: Optional[int] = None) -> List[GPUMetrics]:
        """
        ดึง history ของ metrics
        
        Args:
            last_n: จำนวน metrics ล่าสุดที่ต้องการ (None = ทั้งหมด)
            
        Returns:
            List ของ GPUMetrics
        """
        if last_n is None:
            return self.metrics_history.copy()
        else:
            return self.metrics_history[-last_n:]
    
    def get_average_metrics(self, last_n: int = 60) -> Optional[GPUMetrics]:
        """
        คำนวณค่าเฉลี่ยของ metrics
        
        Args:
            last_n: จำนวน metrics ที่ใช้คำนวณ
            
        Returns:
            GPUMetrics ที่เป็นค่าเฉลี่ย
        """
        if not self.metrics_history:
            return None
        
        recent = self.metrics_history[-last_n:]
        
        avg_metrics = GPUMetrics(
            timestamp=datetime.now(),
            utilization_percent=sum(m.utilization_percent for m in recent) / len(recent),
            memory_used_gb=sum(m.memory_used_gb for m in recent) / len(recent),
            memory_total_gb=recent[0].memory_total_gb,
            temperature_celsius=sum(m.temperature_celsius for m in recent) / len(recent),
            power_watts=sum(m.power_watts for m in recent) / len(recent),
            fan_speed_percent=sum(m.fan_speed_percent for m in recent) / len(recent)
        )
        
        return avg_metrics
    
    def clear_history(self):
        """ล้าง metrics history"""
        self.metrics_history.clear()
        logger.info("Metrics history cleared")
    
    def __del__(self):
        """Cleanup"""
        self.stop_monitoring()
        if self.use_pynvml:
            try:
                import pynvml
                pynvml.nvmlShutdown()
            except:
                pass


if __name__ == "__main__":
    # ทดสอบ GPUMonitor
    import sys
    sys.path.append('.')
    from src.utils import setup_logging
    
    setup_logging()
    
    print("Testing GPUMonitor...")
    
    monitor = GPUMonitor(interval_seconds=1.0)
    
    # ทดสอบ current metrics
    print("\nCurrent metrics:")
    metrics = monitor.get_current_metrics()
    if metrics:
        print(f"  Utilization: {metrics.utilization_percent:.1f}%")
        print(f"  Memory: {metrics.memory_used_gb:.2f} / {metrics.memory_total_gb:.2f} GB")
        print(f"  Temperature: {metrics.temperature_celsius:.1f}°C")
        print(f"  Power: {metrics.power_watts:.1f}W")
    else:
        print("  No GPU detected")
    
    # ทดสอบ monitoring
    print("\nStarting monitoring for 5 seconds...")
    monitor.start_monitoring()
    time.sleep(5)
    monitor.stop_monitoring()
    
    history = monitor.get_metrics_history()
    print(f"Collected {len(history)} metrics")
    
    if history:
        avg = monitor.get_average_metrics()
        print(f"\nAverage metrics:")
        print(f"  Utilization: {avg.utilization_percent:.1f}%")
        print(f"  Memory: {avg.memory_used_gb:.2f} GB")
        print(f"  Temperature: {avg.temperature_celsius:.1f}°C")
    
    print("\nGPUMonitor test completed!")
