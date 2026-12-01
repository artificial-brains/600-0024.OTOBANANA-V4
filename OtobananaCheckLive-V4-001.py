# OTOBANANAの特定の配信者のLive配信の開始を監視するプログラム

import re
import requests
from bs4 import BeautifulSoup
import time
import subprocess
import datetime
import platform
import sys
import os
#import pyautogui
from selenium import webdriver  #@K2024073001
#from selenium.webdriver import webOptions  #@K2024073001
import cv2  #@K2024073001
import pyautogui
import sounddevice as sd
import wave
import numpy as np
#import keyboard  # keyboardの代わりにpynputを使用する。keyboardはroot権限が必要となって使いづらくなった。
from pynput.keyboard import Key, Controller

# for SMTP
import smtplib
from email.mime.text import MIMEText
from email.utils import formatdate

# 送信するメッセージを定義
#LINE_MSG = 'OtobananaCheckLive2.py'

# LINE Notifyのアクセストークンを定義
#token = "MGe8vcZ3MwUcpimQpmtwuTkZIvA2sD7EVPiEsiNvpz8" # アクセストークンに置き換えてください

'''
#LINEメッセージ送信の関数
def LINE_message(msg):
  # APIエンドポイントのURLを定義
  url = "https://notify-api.line.me/api/notify"
  # HTTPリクエストヘッダーの設定 
  headers = {"Authorization" : "Bearer "+ token}
  # 送信するメッセージの設定
  message =  (msg)
  # ペイロードの設定
  payload = {"message" :  message}
  # POSTリクエストの使用 
  r = requests.post(url, headers = headers, params=payload)
  '''

'''
# メールを作成する
def create_message(from_addr, to_addr, bcc_addrs, subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = from_addr
    msg['To'] = to_addr
    msg['Bcc'] = bcc_addrs
    msg['Date'] = formatdate()
    return msg
  '''

'''
# メールを送信する
def send(from_addr, to_addrs, msg):
    smtpobj = smtplib.SMTP("smtp.gmail.com", 587)
    smtpobj.ehlo()
    smtpobj.starttls()
    smtpobj.ehlo()
    smtpobj.login(FROM_ADDRESS, MY_PASSWORD)
    smtpobj.sendmail(from_addr, to_addrs, msg.as_string())
    smtpobj.close()
  '''

# exeに入っているファイルは実行時にuserprofileの"_MEIPASS"等といったフォルダに展開される．その展開されたファイルを読みにいけるようにresource_path()を使用する
def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        # _MEIPASS属性を持っている場合は、_MEIPASSをディレクトリ名の前に付ける
        fname = os.path.join(sys._MEIPASS, relative_path)
    else:
        # スクリプトから実行された場合など、_MEIPASS属性を持っていない場合は、"."を付ける
        fname =  os.path.join(os.path.abspath("."), relative_path)

    return fname

# 指定画像の中心をクリックする関数
def click_img(img: str, **kwargs):
    # 可変長引数を代入
    sleep_time = kwargs.pop('sleep_time', 0.01)  # クリック後の待機時間
    offset_x = kwargs.pop('offset_x', 0)         # 画像認識した座標とクリック座標をx方向にオフセット
    offset_y = kwargs.pop('offset_y', 0)         # 画像認識した座標とクリック座標をy方向にオフセット
    click_lr = kwargs.pop('click_lr', 'left')    # 左クリックor右クリック
    gray_scale = kwargs.pop('gray_scale', True)  # 画像認識時のグレースケールONOFF
    confidence = kwargs.pop('confidence', 0.8)   # 画像認識時の判定度合い
    # 画像を探して中央座標を取得する
    x, y = pyautogui.locateCenterOnScreen(resource_path(f'{img}'), grayscale=gray_scale, confidence=confidence)
    # 座標をクリック
    pyautogui.click(x + offset_x, y + offset_y, button=click_lr)
    # 指定時間の待機
    time.sleep(sleep_time)
    # 見つけた画像の中央座標を返す
    return x, y

# 指定画像の左から1/4の箇所をクリックする関数
def click_img_Left(img: str, **kwargs):
    # 可変長引数を代入
    sleep_time = kwargs.pop('sleep_time', 0.01)  # クリック後の待機時間
    offset_x = kwargs.pop('offset_x', 0)         # 画像認識した座標とクリック座標をx方向にオフセット
    offset_y = kwargs.pop('offset_y', 0)         # 画像認識した座標とクリック座標をy方向にオフセット
    click_lr = kwargs.pop('click_lr', 'left')    # 左クリックor右クリック
    gray_scale = kwargs.pop('gray_scale', True)  # 画像認識時のグレースケールONOFF
    confidence = kwargs.pop('confidence', 0.8)   # 画像認識時の判定度合い
    # 画像を探して中央座標を取得する
    x, y = pyautogui.locateCenterOnScreen(resource_path(f'{img}'), grayscale=gray_scale, confidence=confidence)
    # 中心から左1/4の座標をクリック
    pyautogui.click(x + (offset_x / 4), y + offset_y, button=click_lr)
    # 指定時間の待機
    time.sleep(sleep_time)
    # 見つけた画像の中央座標を返す
    return x, y

# 指定画像が表示されるのを待つ関数。クリックはしない
# 引数：wait_limit は、表示を確認しながら待つ時間。wait_limit[秒]
def wait_img(*args, **kwargs):
    # 可変長引数を代入
    wait_limit = kwargs.pop('wait_limit', 60) * 5  # 待機時間（int）
    gray_scale = kwargs.pop('gray_scale', True)    # 画像認識時のグレースケールONOFF
    confidence = kwargs.pop('confidence', 0.8)     # 画像認識時の判定度合い
    # 待機時間ループ
    for _ in range(wait_limit):
        # 複数画像設定時のループ
        for img in args:
            try:
                # 画像認識に成功すればget_imgを定義
                if pyautogui.locateOnScreen(resource_path(f'{img}'), grayscale=gray_scale, confidence=confidence):
                    get_img = img
                    break
            except pyautogui.ImageNotFoundException:
                pass
        # get_imgが定義されていればreturnでループ脱出
        if 'get_img' in locals():
            return get_img
        # returnで脱出するまで0.2秒待機を続ける
        time.sleep(0.2)

# 指定画像が表示されなくなるまで待つ関数。クリックはしない
# 引数：wait_limit は、確認しながら待つ時間。wait_limit[秒]
def wait_while_img_is_displayed(*images, **options):
    # 可変長引数を代入
    wait_limit = options.pop('wait_limit', 60) * 5  # 待機時間（int）
    gray_scale = options.pop('grayscale', True)     # 画像認識時のグレースケールONOFF
    confidence = options.pop('confidence', 0.8)     # 画像認識時の判定度合い
    get_img = [True for _ in range(len(images))]
    # 待機時間ループ
    for _ in range(wait_limit):
        # 複数画像設定時のループ
        for i, img in enumerate(images):
            try:
                # 画像認識しなければget_imgをFalseにする
                if pyautogui.locateOnScreen(resource_path(f'{img}'), grayscale=gray_scale, confidence=confidence) is None:
                    get_img[i] = False
            except pyautogui.ImageNotFoundException:
                get_img[i] = False
        # get_imgがすべてFalseになったらループを抜ける
        if not any(get_img):
            return True
        # 0.2秒待機
        time.sleep(0.2)
    return False

# wavファイル鳴動
def playsound(fname):
    wf = wave.open(fname)
    fs = wf.getframerate()
    data = wf.readframes(wf.getnframes())
    data = np.frombuffer(data, dtype='int16')

    sd.play(data, fs)
    status = sd.wait()


# 画面を更新する（音声投稿画面とライブ配信画面を切り替えることで画面を更新する方法）
def reloadDisplay(loop_cnt):

    time.sleep(3) # 安定するまで待つ

    #print("loop_cnt： {0}".format(loop_cnt))

    if ((loop_cnt % 2)==1):
        # 「ライブ配信」ボタンを押す
        wait_img('LiveBtn-Win-otobanana.png', wait_limit=30)
        # 指定した画像(「ライブ配信 音声投稿 タイムライン」の並んだボタン)の左から1/4箇所（ライブ配信）をクリックする
        r18btn_x, r18btn_y = click_img('LiveBtn-Win-otobanana.png')
    else:
        # 「タイムライン」ボタンを押す
        wait_img('TimelineBtn-Win-otobanana.png', wait_limit=30)
        # 指定した画像(「タイムライン」ボタン)の中央をクリックする
        r18btn_x, r18btn_y = click_img('TimelineBtn-Win-otobanana.png')

    time.sleep(5)  # 安定するまで待つ


# main関数
if __name__ == "__main__":

  # プログラム名とバージョンを表示する
    print("OTOBANANAライブ配信チェックプログラム(OtobananaCheckLive)    Ver.4.01")
    
    #BeautifulSoupの設定
    headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:61.0) Gecko/20100101 Firefox/61.0"}

    print("Running on " + sys.platform)  # OSの種類を表示する

    pkeyboard = Controller()
    
    url = "https://otobanana.com/deep/user/98982598-1e10-4037-9e78-d73b5fc40690"  # ぽちさんのurl（2024年7月版）
    #url = "https://otobanana.com/users/a282805c-87f0-40ff-8c8c-5ecaf4752fe6"  # 虚さんのurl（2026年12月版）
    #url = "https://otobanana.com/users/665f98a8-6c40-4496-b29c-50009ba69cb7"  # いつきさんのurl（2026年12月版）
    #url = "https://otobanana.com/users/a2a88af7-5300-4f3c-ac5b-a3bc346e794f?type=live"  # 猫宮あゆさんのurl（2026年12月版）
    #url = "https://otobanana.com/deep/user/9dc495b9-5385-418c-98a3-e78509a4a3c1"  # ﾅﾉさんのurl（2026年4月版）
    #url = "https://otobanana.com/deep/user/eabac76b-b9a8-4567-a3d4-5f5e79fbad1b"  # なーさんのurl（2026年4月版）
    #url = "https://otobanana.com/deep/user/9e8bba08-3fe3-4924-b7e8-428762e72e2b"  # ゆんさんのurl
    #url = "https://otobanana.com/deep/user/9d008f1f-8347-433b-8a8f-c7f16d468e92"  # あいまいみーまいんさんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/9968f02b-744c-4d4b-8103-b33176d12e2a"  # もも。さんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/56311466-e734-4a90-b33d-54c26abb4b07"  # リチャードさんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/d7cdb13d-6851-4d78-8971-c70d2fa1bff5"  # べるるさんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/c3120f65-ba76-437c-aeb7-ed4e5d977866"  # pandasさんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/692a90c9-7006-4451-8eae-24708b165406"  # 田中奏多さんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/e7d1b956-268b-4ef7-9bd5-4809df2e9051"  # りやさんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/b837407f-3ba3-445c-a32a-2eba846bd891"  # 魅惑ちゃんさんのurl（2024年7月版）
    #url = "https://otobanana.com/deep/user/a8e37408-5cda-45ea-862d-adcb2f1e3fbe"  # あんこさんのurl（2024年7月版）
    #url = "https://otobanana.com/user/98982598-1e10-4037-9e78-d73b5fc40690/livestream"  # ぽちさんのurl
    #url = "https://otobanana.com/user/be00f768-94e7-444a-bf8c-32d2ed3bacc5/livestream"  # 天沢さんのurl
    #url = "https://otobanana.com/user/d8236ffd-f218-4f55-8af4-23e799096bec/livestream"  # るあさんのurl
    #url = "https://otobanana.com/user/82a4e1d6-d4fb-43bf-ac7c-1a4456ab3d37/livestream"  # ななしさんのurl
    #url = "https://otobanana.com/user/5f3f8d95-2872-4593-a01c-97b20b312e8a/livestream"  # ぷらむさんのurl
    #url = "https://otobanana.com/user/c8a29c98-cbbc-48d5-8f4f-8c95f84dec35/livestream"  # ちぃさんのurl
    #url = "https://otobanana.com/user/30930b56-91ea-4690-bfdf-6c93893b4703/livestream"  # りおんさんのurl
    #url = "https://otobanana.com/user/82a4e1d6-d4fb-43bf-ac7c-1a4456ab3d37/livestream"  # ななしさんのurl
    #url = "https://otobanana.com/user/4270516a-8326-414c-b595-fb6ceb01b237/livestream"  # yuaさんのurl


    #options = webOptions()
    #options.add_argument('--window-position=0,0 --window-size=1280,720')
    #options.add_argument("--headless")
    #options.add_argument("--no-sandbox")
    # options.add_argument('--disable-gpu')  # ページによって必要な場合がある模様

    #driver = webdriver.Chrome(options=options)
    driver = webdriver.Chrome()  # chromを起動する
    #driver.maximize_window()  # chromを画面最大にする。
    #browse_width = 1024
    #browse_height = 720
    browse_width = 1280
    browse_height = 720
    #browse_width = 1920
    #browse_height = 1024
    driver.set_window_size(browse_width, browse_height)  # chromの大きさを指定する
    driver.set_window_position(0,0)  # chromの左上座標を指定する

    driver.get(url)
    time.sleep(3)   # ページが表示されるまで待つ
    #driver.save_screenshot('./ss-otobanana.png')  # スクリーンショットを撮る

    # 最初に表示されるの指定した画像の表示を待つ
    wait_img('firstWindow-Win-otobanana.png', wait_limit=30)
    # 指定した画像の中央をクリックする
    r18btn_x, r18btn_y = click_img('firstWindow-Win-otobanana.png')
    #pyautogui.moveTo(round(browse_width / 4), round(browse_height / 4))  # 真ん中あたりに以後で認識する画像にマウスカーソルが重なると認識できないので、マウスカーソルをずらす
    pyautogui.moveTo(r18btn_x, r18btn_y + round(browse_height / 5))  # マウスカーソルをスクロール可能領域内部に移動する
    pyautogui.click(r18btn_x, r18btn_y + round(browse_height / 5))  # スクロール可能領域をクリックする
    
    # ブラウザを更新するために、F5キーを押す。マウスカーソルが二重に表示される場合があるので、ここで再読み込みしておく
    #pyautogui.press('f5')

    # グレーの丸いリンクボタンが表示されるまで待つ。配信者のホーム画面が表示されるまで待つため。
    if sys.platform == 'win32':
      wait_img('linkBtn-Win-otobanana.png', wait_limit=30)
    else:
      wait_img('linkBtn-Linux-otobanana.png', wait_limit=30)

    time.sleep(5)   # クリック後のページが表示されるまで待つ。配信者のアイコンより黄色いフォローボタンが先に表示されるため

    # ループ回数カウンタを初期化する
    loop_cnt = 0
    print("確認先URL： {0}".format(url))

    # 下カーソルキーを複数回押し、下方向へスクロールする。上記pyautogui.scroll関数は、スクロール量を調整しにくいため、こちらを使う。FullHDで5回、HDで10回押す。
    for loop in range(0, 12):
        pyautogui.press('down')

    while True:

        # ログファイルオープン
        logf = open("./OtobananaCheckLive8.log", mode="a")
        
        # 現在時刻を表示する
        now = datetime.datetime.now()
        print(now.strftime("B:%Y-%m-%d %H:%M:%S"))

        # 現在時刻をログに書き込む
        logf.write(now.strftime("B:%Y-%m-%d %H:%M:%S") + "\n")

        # ライブ中アイコンが表示するくらいスクロールする。負の値で下方向へスクロールする
        #pyautogui.scroll(-11)
        '''
        # 下カーソルキーを複数回押し、下方向へスクロールする。上記pyautogui.scroll関数は、スクロール量を調整しにくいため、こちらを使う。FullHDで5回、HDで10回押す。
        for loop in range(0, 10):
        #for loop in range(0, 5):
            pyautogui.press('down')
        time.sleep(1) # 安定するまで待つ
        '''

        # ライブ中アイコンを探す
        # 画像を探して中央座標を取得する
        try:
            driver.save_screenshot('./CurrentR18LiveScreen-otobanana.png')  # スクリーンショットを撮る

            # R18LiveIconが表示されていない場合は、例外が発生し、このループから抜ける。
            try:
                # Windows環境でのR18LiveIconチェック
                x, y = pyautogui.locateCenterOnScreen(resource_path('R18LiveIcon-Win-otobanana.png'), confidence=0.8)
            except:
                # Linux環境でのR18LiveIconチェック
                x, y = pyautogui.locateCenterOnScreen(resource_path('R18LiveIcon-Linux-otobanana.png'), confidence=0.8)

            # ライブが開始されていたら、現在時刻をログに書き込む
            now = datetime.datetime.now()
            starttime_str = now.strftime("B:%Y-%m-%d %H:%M:%S")
            logf.write(starttime_str + " ***** <<R18>> Live is started!! *****\n")
            
            # LIVE配信開始していたら、ビープを複数回1秒間隔で鳴動する
            for loop in range(0, 300):
                # 開始時刻を表示し、ビープ音(0x07)を鳴動する
                print(starttime_str + " ***** <<R18>> Live is started!! *****\007")

                # WAVファイルを再生する
                playsound(resource_path("voice.wav"))

                # 関数の呼び出し
                #LINE_message(LINE_MSG + starttime_str)

                # 1秒待つ
                time.sleep(1)
                
                # 「ESC」キー押下で終了
                #if keyboard.is_pressed('esc'):
                if pkeyboard.press(Key.esc):  # keyboardの代わりにpynputを使用する。keyboardはroot権限が必要となって使いづらくなった。
                    sys.exit()

        except:
            # ライブが開始されていなかったら
            #time.sleep(3)  # 指定秒数待つ
            pass  # 例外が発生しても、停止させず、何もしない。
            
        loop_cnt = loop_cnt + 1
        if ((loop_cnt % 30) == 0):
            loop_cnt = 0
            
        # ログファイルをクローズする
        logf.close()

        # 次のチェックまで待つ
        # ループ回数の秒数を待ちながらESCキー押下時は終了する
        '''
        for loop in range(0, 20):  # 50の時は1ループが2分間になってしまったので、少し短くする。
            # 待つ
            time.sleep(1)

            # 「ESC」キー押下で終了
            #if keyboard.is_pressed('esc'):
            if pkeyboard.press(Key.esc):  # keyboardの代わりにpynputを使用する。keyboardはroot権限が必要となって使いづらくなった。
                sys.exit()
        '''

        # 画面を更新する。
        reloadDisplay(loop_cnt)
        
        # クリック後のページが表示されるまで待つ。配信者のアイコンより黄色いフォローボタンが先に表示されるため
        # ループ回数の秒数を待ちながらESCキー押下時は終了する
        #for loop in range(0, 20):
        for loop in range(0, 50):
            # 待つ
            time.sleep(1)

            # 「ESC」キー押下で終了
            #if keyboard.is_pressed('esc'):
            if pkeyboard.press(Key.esc):  # keyboardの代わりにpynputを使用する。keyboardはroot権限が必要となって使いづらくなった。
                sys.exit()
        #time.sleep(5)   # クリック後のページが表示されるまで待つ。配信者のアイコンより黄色いフォローボタンが先に表示されるため
        #time.sleep(10) # 安定するまで待つ
        #driver.save_screenshot('./AfterF5-otobanana.png')  # スクリーンショットを撮る

    driver.quit()
    quit()
