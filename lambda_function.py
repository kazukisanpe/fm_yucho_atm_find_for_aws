# coding:utf-8

import os
import json
from linebot import LineBotApi
from linebot.models import TextSendMessage
from bs4 import BeautifulSoup

from bs4.element import PageElement
import requests
import re

# 環境変数からLINE Botのチャネルアクセストークンを取得
LINE_CHANNEL_ACCESS_TOKEN = os.environ['LINE_CHANNEL_ACCESS_TOKEN']
# チャネルアクセストークンを使用して、LineBotApiのインスタンスを作成
LINE_BOT_API = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)

def lambda_handler(event, context):
  try:
    # LINEからメッセージを受信
    if event['events'][0]['type'] == 'message':
      # メッセージタイプがテキストの場合
      if event['events'][0]['message']['type'] == 'text':
        # リプライ用トークン
        replyToken = event['events'][0]['replyToken']
        # 受信メッセージ
        messageText = event['events'][0]['message']['text']
        print('リプライ用トークン:'+replyToken)
        print('受信メッセージ:'+messageText)
        # メッセージを返信
        LINE_BOT_API.reply_message(replyToken, TextSendMessage(text=fmYuchoAtm(messageText)))
  
  # エラーが起きた場合
  except Exception as e:
    print(e)
    return {'statusCode': 500, 'body': json.dumps('Exception occurred.')}
  
  return {'statusCode': 200, 'body': json.dumps('Reply ended normally.')}


###############################################
#ファミリーマートゆうちょATMのテキスト作成
###############################################
def fmYuchoAtm(search_pref):
    #############################################################
    # 検索文字列が京都府の場合の検索
    ############################################################# 
    #search_pref = "東京都府中"
    kyouto_flg = 0
    if search_pref == "京都府" or search_pref == "京都":
        kyouto_flg = 1

    #############################################################
    # データの処理
    #############################################################
    
    # Webページを取得して解析する
    load_url = "https://tamatora.36nyan.com/?p=6347#i-9"

    html = requests.get(load_url)
    soup = BeautifulSoup(html.text, "html.parser")
    elems = soup.find_all(href=re.compile("https://map.japanpost.jp/smt/search/inf/")) 
    
    #############################################################
    # ゆうちょATMのあるファミリーマートを検索
    #############################################################
    ##検索文字列と部分一致するファミマゆうちょATMの店舗を検索
    #表示する
    line_text = "\"" + search_pref + "\"" + "のゆうちょATMのある店舗（上位5件）"
    cnt = 0
    for elem in elems:
        # 上位5件でループ抜け
        if cnt == 5:
            break
        if search_pref in elem.contents[0]:
            #"京都府"を検索した際に"東京都府中"の地名も混ざってしまうため
            if elem.contents[0][0:3] != "京都府" and kyouto_flg == 1:
                continue
            #店舗数インデックス
            cnt = cnt + 1
            #住所に載ってるリンクの遷移ページより店名を取得
            html_2 = requests.get(elem.attrs['href'])
            soup_2 = BeautifulSoup(html_2.text, "html.parser")
            elems_2 = soup_2.select_one("[class='icon-heading03']")
            #店舗名が取得できたかできていないか
            if elems_2 != None:
                #店名を出力
                line_text += "\n\n" + str(cnt) + ":" + elems_2.contents[0]
                #お店の住所を表示
                line_text += "\n" + "住所：" + elem.contents[0]
            else:
                # ファミリーマートの情報が取得できなかったとき
                line_text += "\n\n" + "\"" + elem.contents[0]+ "\"" + "のファミリーマートは現在存在していないか情報がありません"
        
    if cnt == 0:
        #ループに一度も入らなかったとき
        line_text += "\n\n店舗が存在しません"
    # ラインテキストを返却
    print(line_text)
    return line_text