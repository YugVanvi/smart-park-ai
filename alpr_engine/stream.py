import time
import urllib.request
import cv2
import numpy as np

class MjpegStreamReader:
    """
    Reader for MJPEG HTTP video streams.
    Handles network reconnections and parses JPEG frames from TCP stream chunks.
    """
    def __init__(self, stream_url):
        self.url = stream_url
        self.stream = None
        self.bytes_data = b''
        self.connect()

    def connect(self):
        """
        Connect/reconnect to the HTTP MJPEG stream. Retries with delay until successful.
        """
        while True:
            try:
                print(f"Connecting to {self.url} ...")
                self.stream = urllib.request.urlopen(self.url, timeout=10)
                print("Connection successful!")
                self.bytes_data = b''
                break
            except Exception as e:
                # Silently wait and retry to prevent terminal spam
                time.sleep(1)

    def read_frame(self):
        """
        Read chunks from the connection and extract the next complete JPEG frame.
        Reinitializes connection automatically if socket drops or timeouts occur.
        """
        while True:
            try:
                chunk = self.stream.read(4096)
                if not chunk:
                    self.connect()
                    continue
                self.bytes_data += chunk
            except Exception as e:
                self.connect()
                continue

            # Find start (0xffd8) and end (0xffd9) of a JPEG image block
            a = self.bytes_data.find(b'\xff\xd8')
            if a != -1:
                b = self.bytes_data.find(b'\xff\xd9', a)
                if b != -1:
                    jpg = self.bytes_data[a:b+2]
                    self.bytes_data = self.bytes_data[b+2:]
                    
                    # Prevent unbounded memory usage in the buffer
                    if len(self.bytes_data) > 65536:
                        self.bytes_data = b''
                        
                    if len(jpg) > 0:
                        decoded_frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
                        if decoded_frame is not None:
                            return decoded_frame
