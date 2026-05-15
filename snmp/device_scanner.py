import ipaddress
import threading
from pythonping import ping

class DeviceScanner:
    def __init__(self, network_cidr, progress_callback=None, result_callback=None):
        self.network_cidr = network_cidr
        self.progress_callback = progress_callback
        self.result_callback = result_callback
        self.active_devices = []
        self._stop_event = threading.Event()

    def scan(self):
        try:
            network = ipaddress.IPv4Network(self.network_cidr, strict=False)
            hosts = list(network.hosts())
            total_hosts = len(hosts)
            
            threads = []
            
            # Simple chunking for threads
            def ping_host(ip_str):
                if self._stop_event.is_set():
                    return
                try:
                    response = ping(ip_str, count=1, timeout=1)
                    if response.success():
                        self.active_devices.append(ip_str)
                        if self.result_callback:
                            self.result_callback(ip_str)
                except Exception:
                    pass

            for i, host in enumerate(hosts):
                if self._stop_event.is_set():
                    break
                
                t = threading.Thread(target=ping_host, args=(str(host),))
                threads.append(t)
                t.start()
                
                if self.progress_callback:
                    self.progress_callback(int((i / total_hosts) * 100))
                    
                # Limit active threads to avoid crashing
                if len(threads) >= 50:
                    for t in threads:
                        t.join()
                    threads = []

            for t in threads:
                t.join()

            if self.progress_callback:
                self.progress_callback(100)

        except Exception as e:
            print(f"Scanner error: {e}")

    def stop(self):
        self._stop_event.set()

    def start_scan_thread(self):
        t = threading.Thread(target=self.scan)
        t.daemon = True
        t.start()
        return t
