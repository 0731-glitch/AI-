"""调试脚本"""
import traceback
import sys
sys.stdout.reconfigure(encoding='utf-8')

# 测试所有可能出错的地方
test_resume = """张三
13812345678
zhangsan@example.com

教育背景：
北京大学 计算机科学与技术 硕士

技能：
Python, Java, MySQL
"""

print("=" * 50)
print("测试简历解析...")
print("=" * 50)

try:
    from skills.resume_parser import resume_parser
    result = resume_parser(resume_text=test_resume)
    print(f"✓ 简历解析成功")
    print(f"  - 姓名: {result.get('name', 'N/A')}")
    print(f"  - 技能: {result.get('skills', [])}")
except Exception as e:
    print(f"✗ 简历解析失败: {e}")
    traceback.print_exc()

print()
print("=" * 50)
print("测试人岗匹配...")
print("=" * 50)

try:
    from skills.skill_matcher import skill_matcher
    skills = ["Python", "Java", "MySQL"]
    result = skill_matcher(skills=skills)
    print(f"✓ 人岗匹配成功")
    print(f"  - 匹配岗位数: {len(result.get('matches', []))}")
except Exception as e:
    print(f"✗ 人岗匹配失败: {e}")
    traceback.print_exc()

print()
print("=" * 50)
print("测试Agent调度...")
print("=" * 50)

try:
    from engine.agent import agent
    # 测试意图识别
    intent = agent.get_intent_from_text("帮我看看简历")
    print(f"✓ 意图识别成功: {intent}")
except Exception as e:
    print(f"✗ Agent调度失败: {e}")
    traceback.print_exc()

print()
print("=" * 50)
print("所有测试完成!")
print("=" * 50)
