import rclpy
from rclpy.node import Node
from std_msgs.msg import String
# from audio_common_msgs.msg import AudioData # Uncomment if subscribing to a ROS audio topic

import whisper # OpenAI Whisper library
import numpy as np
import pyaudio # For local audio capture (if not subscribing to a ROS audio topic)

class WhisperTranscriptionNode(Node):
    def __init__(self):
        super().__init__('whisper_transcription_node')
        self.declare_parameter('model_name', 'base')
        self.model_name = self.get_parameter('model_name').get_parameter_value().string_value
        
        self.get_logger().info(f'Loading Whisper model: {self.model_name}...')
        self.model = whisper.load_model(self.model_name)
        self.get_logger().info('Whisper model loaded.')

        # Publisher for transcribed text
        self.transcription_publisher = self.create_publisher(String, '/voice_commands', 10)

        # Subscriber for audio data (if using ROS audio topic)
        # self.audio_subscription = self.create_subscription(
        #     AudioData,
        #     '/audio/data',
        #     self.audio_callback,
        #     10
        # )
        # self.get_logger().info('Subscribing to /audio/data topic for audio input.')

        # For demonstration/testing, directly capturing audio from microphone
        self.p = pyaudio.PyAudio()
        self.stream = self.p.open(format=pyaudio.paInt16,
                                  channels=1,
                                  rate=16000,
                                  input=True,
                                  frames_per_buffer=1024)
        self.get_logger().info('Microphone audio capture started. Transcribing every 5 seconds.')
        self.timer = self.create_timer(5.0, self.transcribe_microphone_audio) # Transcribe every 5 seconds

    def transcribe_microphone_audio(self):
        frames = []
        # Capture 5 seconds of audio
        for _ in range(0, int(16000 / 1024 * 5)): 
            data = self.stream.read(1024)
            frames.append(data)
        
        audio_data = np.frombuffer(b''.join(frames), dtype=np.int16).flatten().astype(np.float32) / 32768.0
        
        # Perform transcription
        result = self.model.transcribe(audio_data, language="en")
        transcribed_text = result["text"]

        if transcribed_text.strip():
            msg = String()
            msg.data = transcribed_text.strip()
            self.transcription_publisher.publish(msg)
            self.get_logger().info(f'Transcribed: "{msg.data}"')

    # If subscribing to a ROS audio topic, use this callback
    # def audio_callback(self, msg):
    #     # Convert ROS AudioData to a format Whisper can use
    #     audio_data = np.frombuffer(msg.data, dtype=np.int16).flatten().astype(np.float32) / 32768.0
    #     result = self.model.transcribe(audio_data, language="en")
    #     transcribed_text = result["text"]
    #     if transcribed_text.strip():
    #         string_msg = String()
    #         string_msg.data = transcribed_text.strip()
    #         self.transcription_publisher.publish(string_msg)
    #         self.get_logger().info(f'Transcribed: "{string_msg.data}"')

    def destroy_node(self):
        self.stream.stop_stream()
        self.stream.close()
        self.p.terminate()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = WhisperTranscriptionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
