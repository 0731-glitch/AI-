"""模拟Streamlit环境测试"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

# 用户粘贴的简历内容
user_resume_text = """张三
13812345678
test@example.com

教育背景：
北京大学 计算机科学与技术 硕士

技能：
Python, Java, MySQL
"""

print("=" * 60)
print("模拟Streamlit环境测试简历解析")
print("=" * 60)

# 模拟 main.py 中的处理逻辑
try:
    print("\n[Step 1] 导入模块...")
    from skills.resume_parser import resume_parser
    print("  OK - resume_parser 导入成功")
    
    print("\n[Step 2] 调用 resume_parser...")
    result = resume_parser(resume_text=user_resume_text)
    print(f"  OK - 返回结果类型: {type(result)}")
    print(f"  OK - success: {result.get('success')}")
    
    if result.get('success'):
        print("\n[Step 3] 显示解析结果...")
        print(f"  姓名: {result.get('name', 'N/A')}")
        print(f"  邮箱: {result.get('email', 'N/A')}")
        print(f"  电话: {result.get('phone', 'N/A')}")
        print(f"  技能: {result.get('skills', [])}")
        print("\n" + "=" * 60)
        print("测试完成!简历解析正常工作。")
        print("=" * 60)
    else:
        print(f"\n  解析失败: {result.get('error', '未知错误')}")
        
except Exception as e:
    import traceback
    print(f"\n错误发生!")
    print(f"错误类型: {type(e).__name__}")
    print(f"错误信息: {str(e)}")
    print("\n完整错误追踪:")
    traceback.print_exc()
