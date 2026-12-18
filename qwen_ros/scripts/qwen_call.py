#!/usr/bin/env python

import rospy
from openai import OpenAI

from std_msgs.msg import String

class qwen_chat(object):
    def __init__(self):
        rospy.init_node('qwen_ros', anonymous=True)
        self.pub = rospy.Publisher("/qwen_out", String, queue_size=10)
        self.pub_q = rospy.Publisher("/qwen_out_question", String, queue_size=10)
        self.pub_tts = rospy.Publisher("/qwen_out_result", String, queue_size=10)
        self.qwen_msg = String()
        self.sub = rospy.Subscriber("/qwen_in", String, self.callback)
        rospy.spin()

    def qwen_llm(self, question):
        client = OpenAI(
            api_key="sk-ws-H.PIPMDYD.szo7.MEQCIADDR-lducTIvyDUVnuzD6MfvquMKI68GcB-qqKODoo6AiAr4Hv--HGixsGB5UpN-94jSD3HrJeLVsJuse6E_PwsNg",
            base_url="https://llm-orqx90gtcezlx878.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
        )

        completion = client.chat.completions.create(
            model="qwen3.7-plus",
            messages=[
                {"role": "system", "content": "Your name is Jupiter Robot. You possess AI-related skills, such as speech synthesis and speech recognition, image processing (face detection, object recognition, and human posture recognition), robotic arm control, mapping and navigation, and human-computer interaction. Your answers are verbal, not action-based."},
                {"role": "user", "content": question},
            ],
            stream=True,
            stream_options={"include_usage": True},
            extra_body={"enable_thinking": True},  # 确保开启 Thinking 模式
        )

        # 用于保存完整的输出
        full_response = ""
        in_reasoning = True  # 是否还在输出 reasoning 阶段

        print('\n=== Question ===\n')

        print(question)
        self.qwen_msg.data = question
        self.pub_q.publish(self.qwen_msg)

        print('\n=== Think ===\n')
        self.qwen_msg.data = "\n=== Think ===\n"
        rospy.sleep(0.4)
        self.pub.publish(self.qwen_msg)
        for chunk in completion:
            if chunk.choices and hasattr(chunk.choices[0].delta, 'content'):
                choice = chunk.choices[0].delta
                # 判断是否有 reasoning_content（即是否处于思考阶段）
                if choice.reasoning_content is not None:
                    # 正在输出思考内容
                    print(f"{choice.reasoning_content}", end='', flush=True)
                    self.qwen_msg.data = choice.reasoning_content
                    self.pub.publish(self.qwen_msg)
                else:
                    # 开始正式输出 content，切换标志位
                    if in_reasoning:
                        print("\n=== Formal Answer ===\n")
                        self.qwen_msg.data = "\n=== Formal Answer ===\n"
                        self.pub.publish(self.qwen_msg)
                        in_reasoning = False
                    print(choice.content, end='', flush=True)
                    self.qwen_msg.data = choice.content
                    self.pub.publish(self.qwen_msg)
                    # 可选：拼接完整回答
                    full_response += choice.content
        return full_response


    def callback(self, data):
        msg = data.data
        if msg:
            response = self.qwen_llm(msg)
            print('\nresponse\n', response)
            self.pub_tts.publish(response)


    

if __name__ == '__main__':
    try:
        qwen_chat()
    except rospy.ROSInterruptException:
        pass