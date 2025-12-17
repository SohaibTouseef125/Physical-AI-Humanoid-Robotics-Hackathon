import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import os
import requests # For conceptual API call to an LLM

class LLMTaskPlannerNode(Node):
    def __init__(self):
        super().__init__('llm_task_planner_node')
        
        self.declare_parameter('llm_api_endpoint', os.getenv('LLM_API_ENDPOINT', 'http://localhost:8000/llm_api')) # Configurable LLM API endpoint
        self.llm_api_endpoint = self.get_parameter('llm_api_endpoint').get_parameter_value().string_value
        
        self.declare_parameter('robot_capabilities_description', self.get_default_capabilities_description())
        self.robot_capabilities_description = self.get_parameter('robot_capabilities_description').get_parameter_value().string_value

        # Subscriber for voice commands (transcribed text from Whisper)
        self.subscription = self.create_subscription(
            String,
            '/voice_commands',
            self.voice_command_callback,
            10
        )
        self.get_logger().info('Subscribing to /voice_commands topic.')

        # Publisher for structured task plans (e.g., as JSON string)
        self.task_plan_publisher = self.create_publisher(String, '/robot_task_plan', 10)
        self.get_logger().info('Publishing to /robot_task_plan topic.')

    def get_default_capabilities_description(self):
        # This is a simplified description. In a real system, this would be more detailed
        # and potentially loaded from a configuration file or dynamically generated.
        return """
        Available tools:
        - navigate_to_location(location: str): Moves the robot to a specified location in the environment.
        - grasp_object(object_name: str): Instructs the robot's manipulator to grasp a specific object.
        - place_object(location: str): Places the currently held object at a specified location.
        - identify_object(object_name: str): Uses robot vision to identify a specified object.
        """

    def voice_command_callback(self, msg):
        command_text = msg.data
        self.get_logger().info(f'Received voice command: "{command_text}"')

        # Construct the prompt for the LLM
        prompt = f"""
        You are a helpful robot assistant. Your goal is to generate a sequence of actions for the robot to perform based on user commands.
        
        Use the following tools:
        {self.robot_capabilities_description}

        Generate a JSON array of tool calls for the following user command. Each tool call should be a JSON object with "tool" and "args" keys. "args" should be a dictionary of parameter names and values. If no tool is appropriate, return an empty array.

        Example:
        User: "Go to the kitchen and grab the apple."
        Plan: [
          {{"tool": "navigate_to_location", "args": {{"location": "kitchen"}}}},
          {{"tool": "grasp_object", "args": {{"object_name": "apple"}}}}
        ]

        User: "{command_text}"
        Plan:
        """

        # --- Conceptual LLM API Call ---
        # In a real scenario, you would send this prompt to an actual LLM API
        # (e.g., OpenAI GPT-4, Gemini, Llama2, etc.) and get a response.
        # For this example, we'll simulate a response or use a simple rule-based parser.

        task_plan = []
        try:
            # Simulate LLM response for demonstration
            if "go to kitchen" in command_text.lower():
                task_plan.append({"tool": "navigate_to_location", "args": {"location": "kitchen"}})
            if "grab apple" in command_text.lower() or "get apple" in command_text.lower():
                task_plan.append({"tool": "grasp_object", "args": {"object_name": "apple"}})
            if "put down" in command_text.lower():
                task_plan.append({"tool": "place_object", "args": {"location": "current_location"}})
            
            # Here you would typically parse the LLM's JSON response
            # For a real LLM, you might do something like:
            # response = requests.post(self.llm_api_endpoint, json={"prompt": prompt})
            # llm_output = response.json()["text"]
            # task_plan = json.loads(llm_output) # Assuming LLM returns valid JSON

            self.get_logger().info(f"Generated task plan: {task_plan}")
            
            # Publish the structured task plan
            plan_msg = String()
            plan_msg.data = json.dumps(task_plan)
            self.task_plan_publisher.publish(plan_msg)

        except json.JSONDecodeError:
            self.get_logger().error("LLM returned malformed JSON for task plan.")
        except Exception as e:
            self.get_logger().error(f"Error processing command with LLM: {e}")


def main(args=None):
    rclpy.init(args=args)
    llm_task_planner = LLMTaskPlannerNode()
    rclpy.spin(llm_task_planner)
    llm_task_planner.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
