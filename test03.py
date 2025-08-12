"""
Step 3: 반복(Cycle)이 있는 LangGraph Agent
목표: 조건을 만족할 때까지 반복하는 로직 구현
예제: 적절한 길이의 답변을 생성할 때까지 반복
"""

from typing import TypedDict, Literal, List
from langgraph.graph import StateGraph, END

# 1. State 정의 - 반복 관련 정보 추가
class IterativeState(TypedDict):
    question: str           # 사용자 질문
    answer: str            # 현재 답변
    iteration_count: int   # 반복 횟수
    quality_score: float   # 답변 품질 점수
    history: List[str]     # 이전 답변들의 기록

# 2. Node 함수들
def generate_answer_node(state: IterativeState) -> IterativeState:
    """답변을 생성하는 노드"""
    question = state["question"]
    iteration = state["iteration_count"]
    
    # 반복할수록 답변이 개선되는 시뮬레이션
    if iteration == 0:
        # 첫 번째 시도: 너무 짧은 답변
        answer = "파이썬은 프로그래밍 언어입니다."
    elif iteration == 1:
        # 두 번째 시도: 조금 더 자세히
        answer = "파이썬은 배우기 쉽고 강력한 프로그래밍 언어입니다. 다양한 분야에서 사용됩니다."
    elif iteration == 2:
        # 세 번째 시도: 충분히 자세히
        answer = """파이썬은 1991년 귀도 반 로섬이 개발한 고급 프로그래밍 언어입니다. 
        간결하고 읽기 쉬운 문법을 가지고 있어 초보자도 쉽게 배울 수 있습니다.
        웹 개발, 데이터 분석, 인공지능, 자동화 등 다양한 분야에서 널리 사용됩니다."""
    else:
        # 더 이상 개선하지 않음
        answer = state["answer"]
    
    print(f"🔄 반복 {iteration + 1}회차 답변 생성")
    print(f"   답변 길이: {len(answer)}자")
    
    # 이전 답변들을 히스토리에 저장
    history = state.get("history", [])
    if state.get("answer"):
        history.append(state["answer"])
    
    return {
        **state,
        "answer": answer,
        "iteration_count": iteration + 1,
        "history": history
    }

def evaluate_answer_node(state: IterativeState) -> IterativeState:
    """답변의 품질을 평가하는 노드"""
    answer = state["answer"]
    
    # 간단한 품질 평가 로직
    # 실제로는 LLM을 사용하거나 더 복잡한 로직 사용
    score = 0.0
    
    # 길이 체크 (100자 이상이면 가점)
    if len(answer) > 100:
        score += 0.5
    
    # 키워드 체크
    important_keywords = ["프로그래밍", "언어", "개발", "파이썬"]
    for keyword in important_keywords:
        if keyword in answer:
            score += 0.125
    
    print(f"📊 품질 평가 점수: {score:.2f}/1.0")
    
    return {
        **state,
        "quality_score": score
    }

def improve_feedback_node(state: IterativeState) -> IterativeState:
    """개선 피드백을 생성하는 노드"""
    score = state["quality_score"]
    
    if score < 0.5:
        feedback = "답변이 너무 짧습니다. 더 자세히 설명해주세요."
    elif score < 0.8:
        feedback = "좋지만 조금 더 구체적인 예시나 설명이 필요합니다."
    else:
        feedback = "훌륭한 답변입니다!"
    
    print(f"💬 피드백: {feedback}")
    
    return state

# 3. 🌟 핵심: Cycle을 제어하는 조건 함수
def should_continue(state: IterativeState) -> Literal["continue", "end"]:
    """계속 반복할지 종료할지 결정"""
    score = state["quality_score"]
    iteration = state["iteration_count"]
    
    # 종료 조건들
    if score >= 0.8:  # 품질이 충분히 좋으면
        print("✅ 품질 목표 달성! 종료합니다.")
        return "end"
    
    if iteration >= 3:  # 최대 3번까지만 시도
        print("⚠️ 최대 반복 횟수 도달! 종료합니다.")
        return "end"
    
    # 계속 개선
    print("🔄 품질이 부족합니다. 다시 시도합니다...")
    return "continue"

# 4. Graph 구성 - Cycle 포함!
def create_iterative_agent():
    workflow = StateGraph(IterativeState)
    
    # 노드 추가
    workflow.add_node("generate", generate_answer_node)
    workflow.add_node("evaluate", evaluate_answer_node)
    workflow.add_node("feedback", improve_feedback_node)
    
    # 시작점
    workflow.set_entry_point("generate")
    
    # 기본 흐름: generate → evaluate → feedback
    workflow.add_edge("generate", "evaluate")
    workflow.add_edge("evaluate", "feedback")
    
    # 🌟 Cycle 생성: feedback에서 조건에 따라 다시 generate로!
    workflow.add_conditional_edges(
        "feedback",
        should_continue,
        {
            "continue": "generate",  # 다시 생성으로 돌아감 (Cycle!)
            "end": END               # 종료
        }
    )
    
    return workflow.compile()

# 5. 실행 예제
if __name__ == "__main__":
    agent = create_iterative_agent()
    
    print("=" * 70)
    print("🤖 반복 개선 Agent 시작")
    print("=" * 70)
    
    # 초기 상태
    initial_state = {
        "question": "파이썬이 뭔가요?",
        "answer": "",
        "iteration_count": 0,
        "quality_score": 0.0,
        "history": []
    }
    
    # Stream으로 각 단계 관찰
    print("\n📝 질문:", initial_state["question"])
    print("-" * 70)
    
    step_count = 0
    for step in agent.stream(initial_state):
        step_count += 1
        print(f"\n[Step {step_count}]")
        
        # 현재 실행된 노드 확인
        for node_name, node_state in step.items():
            if node_name == "generate":
                print(f"  ✍️  답변 생성 완료")
            elif node_name == "evaluate":
                print(f"  📊 평가 완료: {node_state['quality_score']:.2f}점")
            elif node_name == "feedback":
                print(f"  💭 피드백 생성 완료")
    
    # 최종 결과
    final_state = agent.invoke(initial_state)
    
    print("\n" + "=" * 70)
    print("📋 최종 결과")
    print("=" * 70)
    print(f"최종 답변:\n{final_state['answer']}")
    print(f"\n총 반복 횟수: {final_state['iteration_count']}회")
    print(f"최종 품질 점수: {final_state['quality_score']:.2f}/1.0")
    
    if final_state['history']:
        print(f"\n📜 개선 과정:")
        for i, prev_answer in enumerate(final_state['history']):
            print(f"  {i+1}차 시도: {prev_answer[:50]}...")

"""
실행 결과 예시:
======================================================================
🤖 반복 개선 Agent 시작
======================================================================

📝 질문: 파이썬이 뭔가요?
----------------------------------------------------------------------

[Step 1]
🔄 반복 1회차 답변 생성
   답변 길이: 24자
  ✍️  답변 생성 완료

[Step 2]
📊 품질 평가 점수: 0.25/1.0
  📊 평가 완료: 0.25점

[Step 3]
💬 피드백: 답변이 너무 짧습니다. 더 자세히 설명해주세요.
🔄 품질이 부족합니다. 다시 시도합니다...
  💭 피드백 생성 완료

[Step 4]
🔄 반복 2회차 답변 생성
   답변 길이: 63자
  ✍️  답변 생성 완료

[Step 5]
📊 품질 평가 점수: 0.38/1.0
  📊 평가 완료: 0.38점

[Step 6]
💬 피드백: 답변이 너무 짧습니다. 더 자세히 설명해주세요.
🔄 품질이 부족합니다. 다시 시도합니다...
  💭 피드백 생성 완료

[Step 7]
🔄 반복 3회차 답변 생성
   답변 길이: 180자
  ✍️  답변 생성 완료

[Step 8]
📊 품질 평가 점수: 0.88/1.0
  📊 평가 완료: 0.88점

[Step 9]
💬 피드백: 훌륭한 답변입니다!
✅ 품질 목표 달성! 종료합니다.
  💭 피드백 생성 완료

======================================================================
📋 최종 결과
======================================================================
최종 답변:
파이썬은 1991년 귀도 반 로섬이 개발한 고급 프로그래밍 언어입니다. 
        간결하고 읽기 쉬운 문법을 가지고 있어 초보자도 쉽게 배울 수 있습니다.
        웹 개발, 데이터 분석, 인공지능, 자동화 등 다양한 분야에서 널리 사용됩니다.

총 반복 횟수: 3회
최종 품질 점수: 0.88/1.0

📜 개선 과정:
  1차 시도: 파이썬은 프로그래밍 언어입니다....
  2차 시도: 파이썬은 배우기 쉽고 강력한 프로그래밍 언어입니다. 다양한 분야에서 사용됩니다....
"""

# 🎓 핵심 배운 것:
# - Cycle: 조건을 만족할 때까지 노드를 반복 실행
# - 반복 제어: 최대 횟수 제한, 품질 목표 설정
# - History 관리: 이전 시도들을 기록
# - Stream: 실행 과정을 단계별로 관찰