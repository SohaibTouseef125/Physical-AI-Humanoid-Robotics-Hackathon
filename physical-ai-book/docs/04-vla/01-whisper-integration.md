# Chapter 9: Voice Commands with Whisper

Natural language interaction is a crucial component for intuitive human-robot collaboration. Enabling robots to understand spoken commands allows for more flexible and user-friendly control. This chapter explores how to integrate **OpenAI Whisper**, a powerful automatic speech recognition (ASR) system, to give our humanoid robot the ability to process voice commands.

## 1. Introduction to OpenAI Whisper

OpenAI Whisper is a general-purpose speech recognition model trained on a large dataset of diverse audio. It is capable of transcribing audio into text, identifying the language spoken, and even translating. Its robustness to various accents, background noise, and technical language makes it an excellent choice for robotics applications where clear audio input might not always be guaranteed.

## 2. Why Whisper for Robot Control?

*   **Accuracy**: High accuracy in transcribing speech, leading to reliable command interpretation.
*   **Multilingual Support**: Can recognize and transcribe in multiple languages, offering flexibility.
*   **Robustness**: Performs well in challenging audio environments.
*   **Open Source**: The models and code are open-source, allowing for local deployment and customization.

## 3. Integrating Whisper into a ROS 2 System

To enable our robot to understand voice commands, we'll create a ROS 2 node that captures audio, processes it through the Whisper model, and then publishes the transcribed text to a ROS 2 topic. Other robot nodes (e.g., a task planner) can then subscribe to this topic to receive and act upon the commands.

### Workflow:

1.  **Audio Capture**: The robot (or an external microphone) captures audio. This audio stream can be published as a ROS 2 audio message type.
2.  **Whisper Node**: A dedicated ROS 2 node subscribes to the audio topic.
3.  **Transcription**: The Whisper node uses the Whisper model to convert the audio into a text string.
4.  **Text Publication**: The transcribed text is published to a new ROS 2 topic (e.g., `/voice_commands`).

### Using the Whisper Model

Whisper models can be run locally using Python libraries. You'll need to install the `whisper` Python package.

```bash
pip install -U openai-whisper
```

## 4. Conceptual ROS 2 Whisper Node

Here's a conceptual outline for a ROS 2 node that integrates Whisper:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_common_msgs.msg import AudioData # Assuming audio_common_msgs for audio input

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

        # Or, if directly capturing audio from microphone (for demonstration/testing)
        self.p = pyaudio.PyAudio()
        self.stream = self.p.open(format=pyaudio.paInt16,
                                  channels=1,
                                  rate=16000,
                                  input=True,
                                  frames_per_buffer=1024)
        self.get_logger().info('Microphone audio capture started.')
        self.timer = self.create_timer(5.0, self.transcribe_microphone_audio) # Transcribe every 5 seconds

    def transcribe_microphone_audio(self):
        frames = []
        for _ in range(0, int(16000 / 1024 * 5)): # Capture 5 seconds of audio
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

def main(args=None):
    rclpy.init(args=args)
    node = WhisperTranscriptionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```
*Note: This conceptual node demonstrates direct microphone capture for simplicity. In a real robot setup, you would typically subscribe to a ROS 2 audio topic published by an audio capture node.*

## 5. From Speech to Robot Action

Once the voice command is transcribed into text, it needs to be processed by a higher-level AI system to translate it into executable robot actions. This is where Large Language Models (LLMs) can play a significant role, acting as a semantic parser and task planner.

In the next chapter, we will explore how to use LLMs to interpret these voice commands and generate a sequence of robot tasks, effectively turning natural language instructions into robot behaviors.