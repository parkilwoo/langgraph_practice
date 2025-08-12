"""
Step 1: 가장 간단한 LangGraph Agent
목표: State와 Node의 기본 개념 이해
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END

# 1. State 정의 - Agent의 "메모장" 역할
#    여기에 Agent가 기억해야 할 정보를 담습니다
class SimpleState(TypedDict):
    user_input: str      # 사용자가 입력한 내용
    response: str        # Agent의 응답

# 2. Node 함수 정의 - 실제 "작업"을 수행하는 함수
def greeting_node(state: SimpleState) -> SimpleState:
    """인사를 처리하는 노드"""
    user_input = state["user_input"]
    
    # 간단한 인사 로직
    if "안녕" in user_input:
        response = "안녕하세요! 반갑습니다 😊"
    else:
        response = "무엇을 도와드릴까요?"
    
    # State 업데이트 - 다음 노드에서 사용할 수 있도록
    return {
        "user_input": user_input,
        "response": response
    }

def enhance_response_node(state: SimpleState) -> SimpleState:
    """응답을 개선하는 노드"""
    current_response = state["response"]
    
    # 응답에 추가 문구 붙이기
    enhanced = f"{current_response}\n오늘 하루도 좋은 날 되세요!"
    
    return {
        "user_input": state["user_input"],
        "response": enhanced
    }

# 3. Graph 구성 - 노드들을 연결해서 흐름 만들기
def create_simple_agent():
    # Graph 생성
    workflow = StateGraph(SimpleState)
    
    # Node 추가 - 작업 단계들을 등록
    workflow.add_node("greet", greeting_node)           # 인사 노드
    workflow.add_node("enhance", enhance_response_node)  # 응답 개선 노드
    
    # Edge 추가 - 작업의 흐름을 정의
    workflow.set_entry_point("greet")  # 시작점 설정
    workflow.add_edge("greet", "enhance")  # greet → enhance로 이동
    workflow.add_edge("enhance", END)  # enhance → 종료
    
    # Compile - 실행 가능한 agent로 만들기
    return workflow.compile()

# 4. 실행 예제
if __name__ == "__main__":
    # Agent 생성
    agent = create_simple_agent()
    
    # 테스트 1: "안녕" 포함
    result = agent.invoke({
        "user_input": "안녕하세요!",
        "response": ""
    })
    print(f"입력: {result['user_input']}")
    print(f"응답: {result['response']}")
    print("-" * 50)
    
    # 테스트 2: "안녕" 미포함
    result = agent.invoke({
        "user_input": "도움이 필요해요",
        "response": ""
    })
    print(f"입력: {result['user_input']}")
    print(f"응답: {result['response']}")

"""
실행 결과 예시:
입력: 안녕하세요!
응답: 안녕하세요! 반갑습니다 😊
오늘 하루도 좋은 날 되세요!
--------------------------------------------------
입력: 도움이 필요해요
응답: 무엇을 도와드릴까요?
오늘 하루도 좋은 날 되세요!
"""

# 🎓 핵심 배운 것:
# - State: 데이터를 저장하고 전달하는 공간
# - Node: 실제 작업을 수행하는 함수
# - Edge: Node 간의 연결 (A → B → END)
# - Graph: 전체 작업 흐름을 정의