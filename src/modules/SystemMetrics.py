import threading, psutil
from flask import current_app

from prometheus_client.metrics_core import GaugeMetricFamily, CounterMetricFamily


class SystemMetrics:
    def __init__(self):
        self.cpuUsage = 0
        self.cpuPerCoreUsage = [0];

        process = [
            threading.Thread(target=self.sampleCpu), 
            threading.Thread(target=self.sampleCpuPerCore),
        ]
        for p in process:
            p.start()
        for p in process:
            p.join()
    
    def collect(self):
        cpu = GaugeMetricFamily("wgd_cpu_usage_percent", "Percent CPU usage")
        cpuPerCore = GaugeMetricFamily("wgd_cpu_usage_percent_per_cpu", "CPU usage per core", labels=["cpu"])
        memoryTotal = GaugeMetricFamily("wgd_memory_total_bytes", "Total memory", labels=["memory_type"])
        memoryAvailable = GaugeMetricFamily("wgd_memory_available_bytes", "Total memory available", labels=["memory_type"])
        memoryUsage = GaugeMetricFamily("wgd_memory_usage_percent", "Percent memory used", labels=["memory_type"])
        diskTotal = GaugeMetricFamily("wgd_disk_total_bytes", "Total disk bytes available", labels=["device", "mountpoint"])
        diskUsed = GaugeMetricFamily("wgd_disk_usage_bytes", "Total disk bytes used", labels=["device", "mountpoint"])
        diskFree = GaugeMetricFamily("wgd_disk_free_bytes", "Total disk bytes free", labels=["device", "mountpoint"])
        diskPercentUsage = GaugeMetricFamily("wgd_disk_usage_percent", "Total disk percent used", labels=["device", "mountpoint"])
        networkBytes = CounterMetricFamily("wgd_network_total_bytes", "Total bytes transferred", labels=["interface", "direction"])
        networkPackets = CounterMetricFamily("wgd_network_total_packets", "Total packets transferred", labels=["interface", "direction"])
        networkErrors = CounterMetricFamily("wgd_network_total_errors", "Total packet errors", labels=["interface", "direction"])
        networkDrop = CounterMetricFamily("wgd_network_total_drops", "Total packet drops", labels=["interface", "direction"])

        process = [
            threading.Thread(target=self.sampleCpu), 
            threading.Thread(target=self.sampleCpuPerCore),
        ]
        for p in process:
            p.start()
        for p in process:
            p.join()
            
        try:
            cpu.add_metric([],self.cpuUsage) 
        except Exception as e:
            current_app.logger.error("Get CPU Percent error", e)
            
        try:
            for core,usage in enumerate(self.cpuPerCoreUsage):
                cpuPerCore.add_metric([str(core)], usage)
        except Exception as e:
            current_app.logger.error("Get Per CPU Percent error", e)

        try:
            virtualMemory = psutil.virtual_memory()
            memoryTotal.add_metric(["virtual"], virtualMemory["total"])
            memoryAvailable.add_metric(["virtual"], virtualMemory["available"])
            memoryUsage.add_metric(["virtual"], virtualMemory["percent"])
        except Exception as e:
            current_app.logger.error("Get virtual memory percent error", e)

        try:
            swapMemory = psutil.swap_memory()
            memoryTotal.add_metric(["swap"], swapMemory.total)
            memoryAvailable.add_metric(["swap"], swapMemory.free)
            memoryUsage.add_metric(["swap"], swapMemory.percent)
        except Exception as e:
            current_app.logger.error("Get swap memory percent error", e)
            
        try:
            partitions = psutil.disk_partitions()
            for partition in partitions:
                try:
                    diskUsage = psutil.disk_usage(partition.mountpoint)
                    diskTotal.add_metric([partition.device, partition.mountpoint], diskUsage.total)
                    diskUsed.add_metric([partition.device, partition.mountpoint], diskUsage.used)
                    diskFree.add_metric([partition.device, partition.mountpoint], diskUsage.free)
                    diskPercentUsage.add_metric([partition.device, partition.mountpoint], diskUsage.percent)
                except Exception as e:
                    current_app.logger.error("Get Disk usage error", e)
                
        except Exception as e:
            current_app.logger.error("Get Disk paritions error", e)
            
        try:
            network = psutil.net_io_counters(pernic=True, nowrap=True)
            for interface in network:
                networkBytes.add_metric([interface, "recv"], network[interface].bytes_recv)
                networkPackets.add_metric([interface, "recv"], network[interface].packets_recv)
                networkErrors.add_metric([interface, "recv"], network[interface].errin)
                networkDrop.add_metric([interface, "recv"], network[interface].dropin)
                networkBytes.add_metric([interface, "sent"], network[interface].bytes_sent)
                networkPackets.add_metric([interface, "sent"], network[interface].packets_sent)
                networkErrors.add_metric([interface, "sent"], network[interface].errout)
                networkDrop.add_metric([interface, "sent"], network[interface].dropout)
        except Exception as e:
            current_app.logger.error("Get network error", e)
            
        yield cpu
        yield cpuPerCore
        yield memoryTotal
        yield memoryAvailable
        yield memoryUsage
        yield diskTotal
        yield diskUsed
        yield diskFree
        yield diskPercentUsage
        yield networkBytes
        yield networkPackets
        yield networkErrors
        yield networkDrop

    def sampleCpu(self):
        self.cpuUsage = psutil.cpu_percent(interval=1)

    def sampleCpuPerCore(self):
        self.cpuPerCoreUsage = psutil.cpu_percent(interval=1, percpu=True);