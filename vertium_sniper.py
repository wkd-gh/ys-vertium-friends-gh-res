from playwright.sync_api import sync_playwright
import time, os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

USER_ID = os.getenv("VERTIUM_ID")
USER_PW = os.getenv("VERTIUM_PW")

def run():
    with sync_playwright() as p:
        # 1. 브라우저 설정 (전체화면)
        browser = p.chromium.launch(headless=False, slow_mo=500, args=['--start-maximized'])
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # ==========================================
        # [단계 1] 미리 로그인 해두기
        # ==========================================
        print(">>> [1단계] 로그인을 진행합니다...")
        page.goto("https://www.ys-vertium-friends.co.kr/member/login.php")
        
        # 아이디/비번 입력
        page.fill('//input[@placeholder="아이디"]', USER_ID) 
        page.fill('//input[@placeholder="비밀번호"]', USER_PW) 
        page.click('input[type="submit"][value="로그인"]')
        
        # 로그인 완료 대기
        page.wait_for_load_state('networkidle')
        print(">>> 로그인 완료! 대기 모드로 진입합니다.")

        # ==========================================
        # [단계 2] 00시 정각까지 대기 (타이머)
        # ==========================================
        
        # 목표 시간 설정: "내일 00시 00분 00초" (오늘이 17일이면 18일 00시를 목표로 함)
        now = datetime.now()
        target_time = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        
        # (테스트용) 만약 바로 실행해보고 싶다면 아래 주석을 풀면 5초 뒤에 실행됨
        # target_time = now + timedelta(seconds=5)

        print(f">>> 목표 시간: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(">>> 00시 정각을 기다리는 중입니다... (창을 끄지 마세요)")

        while True:
            current_time = datetime.now()
            # 남은 시간 계산
            time_diff = (target_time - current_time).total_seconds()

            if time_diff <= 0:
                print("\n>>> !!! 00시 정각! 예약을 시작합니다 !!!")
                break
            
            # 남은 시간을 1초마다 출력 (터미널 확인용)
            if time_diff > 1:
                print(f"남은 시간: {int(time_diff)}초", end='\r')
                time.sleep(0.5)
            else:
                # 1초 미만으로 남았을 때는 딜레이 없이 빡빡하게 체크
                pass

        # ==========================================
        # [단계 3] 00시 땡! 예약 페이지 접속 및 클릭
        # ==========================================
        
        target_url = "https://www.ys-vertium-friends.co.kr/live/groom.php?page_step=1&schYear=2026&schMonth=03"
        print(f"3. 예약 페이지 이동: {target_url}")
        
        # 00시가 되자마자 페이지로 이동 (새로고침 효과)
        page.goto(target_url)

        print("4. 날짜 및 호실 선택 중 (2026-03-20, 2호실)...")
        room_selector = 'a[href*="select_date_room(\'2026-03-20\',\'2\',\'2호실\')"]'
        
        # 요소가 뜰 때까지 기다렸다가 클릭
        try:
            # 00시에 서버가 느려질 수 있으므로 타임아웃을 넉넉히 줌
            page.wait_for_selector(room_selector, timeout=10000) 
            page.click(room_selector)
        except Exception as e:
            print(f"오류 발생: 버튼을 찾지 못했습니다. (이미 예약되었거나 페이지 로딩 지연) - {e}")
            # 비상시 스크린샷 찍기 (필요하면 주석 해제)
            # page.screenshot(path="error_screenshot.png")
            return

        print("5. 숙박 기간 선택 (1박)...")
        page.select_option('#bak_num', '1')

        print("6. 인원 선택 (2명)...")
        page.select_option('#pep_num', '2')

        # 알림창 자동 수락
        page.on("dialog", lambda dialog: dialog.accept())
        print("알림창 자동 수락 설정 완료.")

        print("7. '다음' 버튼 클릭...")
        page.click('a[href="javascript:check_frm1();"]')
        
        print("작업 완료. 결과 화면을 유지합니다.")
        # 결과 확인을 위해 1시간 대기 (필요시 조절)
        time.sleep(3600) 

        browser.close()

if __name__ == "__main__":
    run()