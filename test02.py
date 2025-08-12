"""
Step 2: 조건부 분기가 있는 LangGraph Agent
목표: Conditional Edge 이해 - "만약 ~라면" 로직 구현
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# 1. State 정의 - 이번엔 감정 상태도 추가
class MoodState(TypedDict):
    user_input: str
    mood: str  # 감정 상태: positive, negative, neutral
    response: str

# 2. Node 함수들
def analyze_mood_node(state: MoodState) -> MoodState:
    """사용자의 감정을 분석하는 노드"""
    user_input = state["user_input"].lower()
    
    # 간단한 감정 분석
    positive_words = ["좋아", "행복", "기뻐", "최고", "감사"]
    negative_words = ["싫어", "슬퍼", "화나", "최악", "힘들"]
    
    mood = "neutral"  # 기본값
    
    for word in positive_words:
        if word in user_input:
            mood = "positive"
            break
    
    for word in negative_words:
        if word in user_input:
            mood = "negative"
            break
    
    print(f"📊 감정 분석 결과: {mood}")
    
    return {
        **state,  # 기존 state 유지
        "mood": mood
    }

def positive_response_node(state: MoodState) -> MoodState:
    """긍정적인 감정에 대한 응답"""
    return {
        **state,
        "response": "정말 좋은 소식이네요! 기쁨을 함께 나눌 수 있어서 저도 행복해요! 🎉"
    }

def negative_response_node(state: MoodState) -> MoodState:
    """부정적인 감정에 대한 응답"""
    return {
        **state,
        "response": "힘드신 일이 있으신가 봐요. 제가 도울 수 있는 일이 있다면 말씀해주세요. 💙"
    }

def neutral_response_node(state: MoodState) -> MoodState:
    """중립적인 감정에 대한 응답"""
    return {
        **state,
        "response": "네, 이해했습니다. 어떤 도움이 필요하신가요?"
    }

# 3. 🌟 핵심: Conditional Edge 함수
#    이 함수가 "어느 노드로 갈지" 결정합니다
def mood_router(state: MoodState) -> Literal["positive", "negative", "neutral"]:
    """감정에 따라 다음 노드를 결정하는 라우터"""
    mood = state["mood"]
    print(f"🔀 라우팅: {mood} 경로로 이동")
    return mood

# 4. Graph 구성
def create_mood_agent():
    workflow = StateGraph(MoodState)
    
    # 노드 추가
    workflow.add_node("analyze", analyze_mood_node)
    workflow.add_node("positive", positive_response_node)
    workflow.add_node("negative", negative_response_node)
    workflow.add_node("neutral", neutral_response_node)
    
    # 시작점 설정
    workflow.set_entry_point("analyze")
    
    # 🌟 Conditional Edge - 조건에 따라 분기
    workflow.add_conditional_edges(
        "analyze",  # 이 노드에서
        mood_router,  # 이 함수로 판단해서
        {  # 이런 경로들로 분기
            "positive": "positive",
            "negative": "negative",
            "neutral": "neutral"
        }
    )
    
    # 모든 응답 노드는 종료로
    workflow.add_edge("positive", END)
    workflow.add_edge("negative", END)
    workflow.add_edge("neutral", END)
    
    return workflow.compile()

# 5. 실행 예제
if __name__ == "__main__":
    agent = create_mood_agent()
    
    # 테스트 케이스들
    test_cases = [
        "오늘 정말 기뻐요!",
        "너무 힘들고 슬퍼요",
        "날씨가 어떤가요?"
    ]
    
    for test_input in test_cases:
        print(f"\n{'='*60}")
        print(f"입력: {test_input}")
        print("-" * 30)
        
        result = agent.invoke({
            "user_input": test_input,
            "mood": "",
            "response": ""
        })
        
        print(f"응답: {result['response']}")

"""
실행 결과 예시:
============================================================
입력: 오늘 정말 기뻐요!
------------------------------
📊 감정 분석 결과: positive
🔀 라우팅: positive 경로로 이동
응답: 정말 좋은 소식이네요! 기쁨을 함께 나눌 수 있어서 저도 행복해요! 🎉

============================================================
입력: 너무 힘들고 슬퍼요
------------------------------
📊 감정 분석 결과: negative
🔀 라우팅: negative 경로로 이동
응답: 힘드신 일이 있으신가 봐요. 제가 도울 수 있는 일이 있다면 말씀해주세요. 💙

============================================================
입력: 날씨가 어떤가요?
------------------------------
📊 감정 분석 결과: neutral
🔀 라우팅: neutral 경로로 이동
응답: 네, 이해했습니다. 어떤 도움이 필요하신가요?
"""

# 🎓 핵심 배운 것:
# - Conditional Edge: 조건에 따라 다른 경로로 분기
# - Router 함수: 어느 경로로 갈지 결정하는 함수
# - 병렬 경로: 여러 개의 가능한 경로 설정