# quick_test_reviews.py
import logging
from spiders.ctrip_spider import CtripSpider

# 简单日志配置
logging.basicConfig(level=logging.INFO, format='%(message)s')

def quick_test():
    """快速测试评论爬取"""
    spider = CtripSpider()
    
    # 测试一个景点
    test_url = "https://you.ctrip.com/sight/beijing1/230.html"  # 八达岭长城
    
    print("=" * 60)
    print(f"测试评论爬取: {test_url}")
    print("=" * 60)
    
    # 直接尝试获取评论
    reviews = spider.get_sight_reviews(test_url, max_reviews=3)
    
    if reviews:
        print(f"✓ 成功获取 {len(reviews)} 条评论")
        for i, review in enumerate(reviews):
            print(f"\n评论 {i+1}:")
            print(f"  用户: {review.get('user_name', '匿名用户')}")
            print(f"  评分: {review.get('rating', 0)}")
            content = review.get('content', '')
            if content:
                print(f"  内容: {content[:80]}...")
    else:
        print("✗ 没有获取到评论")
        print("尝试手动访问评论页查看原因...")
        
        # 构造评论页URL
        comment_url = test_url.replace('.html', '/review.html')
        print(f"评论页URL可能是: {comment_url}")
        print("请手动访问该链接查看评论是否存在")

if __name__ == "__main__":
    quick_test()