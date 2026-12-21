"""The VPN pages in Traditional Chinese (zh-Hant), written for Taiwan and read in Hong Kong: the guide (T), « on a
computer » (PC), the technical page (HOW, EXTRA) and its diagrams (SCHEMA). Same keys and {placeholders} as the other
languages in vpn_texts.py, vpn_tech_texts.py and vpn_schemas.py, which take them from here. The words are the app's
(精華, 我的國家, 所有地區, 設定 › 國家). UX's read of the Chinese site, 21 Dec 2026: « il faut un zh-hant/vpn/ »."""

T = dict(
    title="VPN 與比賽精華：為什麼有些影片被封鎖，以及怎麼觀看",
    description="官方頻道會把部分精華只開放給特定國家。你所在的地方看得到什麼、VPN 什麼時候派得上用場，以及哪些方案能在電視上使用。",
    h1="VPN 與精華：<em>你所在的地方看得到什麼</em>",
    why_t="為什麼有些精華在你所在的地方被封鎖",
    why1="Ralenti 顯示的精華，是由擁有轉播權的聯賽、球隊和電視頻道發布在 YouTube 上的。許多頻道只在買下轉播權的國家開放影片："
         "例如義大利的 Sky Italia、美國的 CBS、法國的 CANAL+。",
    why2="所以同一場比賽可能有五支官方精華，而你所在的地方一支都看不到。",
    today="<b>今天，{from_c}</b>，Ralenti 在 <b>{total} 場比賽中找到 {n} 場</b>有看得到的精華（{pct}）。"
          "歐冠：<b>{ucl_total} 場中有 {ucl} 場</b>。{from_us_cap}，則是 {ucl_total} 場中有 {ucl_us} 場。",
    to_countries="各國看得到什麼",
    app_t="不用 VPN，Ralenti 會做什麼",
    app1="每一場比賽，Ralenti 都會先找<b>在你的國家看得到</b>的版本，並盡量找你的語言。<b>我的國家</b>（預設）只顯示你所在地看得到的比賽。"
         "<b>所有地區</b>則全部顯示，在你所在地被封鎖的影片會加上鎖頭。",
    app2="Ralenti 本身不會繞過任何限制。它只顯示官方影片，絕不顯示盜版。",
    help_t="VPN 什麼時候有用",
    help1="VPN 會讓你的連線經過另一個國家的伺服器。YouTube 於是認為你在那裡，只開放給那個國家的精華就能播放。",
    help2="它在這些時候有用：",
    help_li=["<b>出國時</b>，想看自己國家的精華；",
             "<b>你的國家沒有某項賽事的官方頻道時</b>；",
             "<b>想看比你所在地更長、或其他語言的精華時</b>。"],
    help3="訂閱之前，請確認你居住的地方允許使用 VPN，也確認你觀看的服務條款接受它。",
    tv_t="在電視上，三個步驟",
    tv_li=["在你的 Android TV、Google TV 或 Fire TV 上安裝 VPN 的 App（下面每個方案都有），或裝在路由器上。",
           "選一個國家：例如看歐冠選美國，看義甲選義大利。",
           "開啟 Ralenti：它會讀取你連線的國家，並提供在那裡看得到的精華。"],
    offers_t="方案比較",
    offers_h="{month}查核。價格為最長期方案的每月費用。",
    prices_where="價格以歐元計，為法國所見的價格：在其他地方可能不同，也可能以其他貨幣顯示。",
    offers_order="排序方式：先列出有免費版的方案，可以不付費試用；再從最便宜排到最貴。",
    row_price="每月價格", row_devices="可同時使用的裝置", row_countries="伺服器所在國家",
    row_refund="退款", row_free="免費版", row_tv="電視 App", row_site="官方網站",
    unlimited="不限", days="{n} 天", yes="有", no="沒有", visit="查看方案",
    opinion_t="我們的看法，各一句話",
    opinion={"privacy": "唯一有<b>免費版</b>的方案，沒有廣告。總部在瑞士，不保留使用紀錄，App 為開放原始碼。"
                        "適合先試試看，也有 Android TV App。",
             "devices": "不限裝置數量，各種電視都有 App。",
             "unblock": "速度快、非常普及，可選的國家最多。",
             "simple": "最容易上手。",
             "cheap": "最便宜，不限裝置數量。"},
    links="<b>連結與透明度。</b>這些連結都通往官方網站。<i>目前沒有任何一個是聯盟行銷連結：Ralenti 不會從中獲利。</i>"
          "如果之後有連結變成聯盟行銷連結，這裡和 App 裡都會標明「聯盟行銷連結」。排序與是否為聯盟行銷無關。",
    affiliate="聯盟行銷連結",
    faq_t="常見問題",
    faq=[("Ralenti 是免費的嗎？", "是的，沒有廣告，也不用註冊。使用 Ralenti 不需要 VPN。"),
         ("這合法嗎？", "Ralenti 只顯示版權方自己發布的影片。在大多數國家使用 VPN 是合法的；有些服務的條款禁止使用。"),
         ("Ralenti 知道我在哪裡嗎？", "它只讀取你連線的國家，用來判斷哪些影片可以播放。"
                                      "不會傳送或保存任何關於你的資料（請見<a href=\"{up}confidentialite/\">隱私權政策</a>）。")],
    c_title="{from_c}看得到的比賽精華",
    c_lead="{From_c}，最近 {total} 場比賽中有 {n} 場至少有一支看得到的官方精華（{pct}）。"
           "以下依賽事列出在那裡看得到什麼，以及哪些只在其他地方播放。",
    c_better="{from_c}較多，{n}/{total}",
    r_col="{in_c}的轉播單位", r_highlights="{name}（精華）", r_mena="（中東與北非）",
    r_foot="轉播單位於{month}查核，僅列主要賽事。空白的欄位表示尚未查核。",
    r_under="轉播單位：{x}", r_paren="{name}（{what}）", r_langs=dict(fr="法語", de="德語", it="義大利語"),
    c_comp="賽事", c_visible="看得到", c_best="最開放的國家",
    c_after="被封鎖的比賽，Ralenti 會告訴你精華在哪裡看得到。你到了那裡，或把 VPN 設成那個國家，就能播放。",
    c_how="在電視上怎麼做",
    c_open_t="{from_c}看得到的頻道", c_closed_t="{from_c}被封鎖的頻道",
    c_foot="每天依 Ralenti 追蹤的官方影片計算。最後更新：{date}。",
    i_title="各國看得到什麼",
    i_lead="依國家列出：最近的比賽中，至少有一支看得到的官方精華的比例，以及被封鎖最多的賽事。",
    i_country="國家", i_share="看得到的比賽", i_worst="被封鎖最多",
    back="VPN 指南", home="首頁", legal="法律資訊", privacy="隱私權", about="關於",
)

PC = dict(
    pc_t="在電腦上，用 ralenti.app/web",
    pc1="在電腦上，不必替整台裝置安裝 VPN：<b>瀏覽器裡的 VPN 就夠了</b>。Ralenti 的 YouTube 播放器在網頁裡執行，"
        "所以 YouTube 和 Ralenti 看到的，都是你在瀏覽器裡選的國家。",
    pc_li=["在瀏覽器安裝你的 VPN 擴充功能，開啟它並選一個國家。",
           "在這個瀏覽器開啟 {web}。上方的旗幟會顯示你選的國家。",
           "只開放給那個國家的精華就能播放。"],
    pc_with="<b>用什麼：</b>你的 VPN 的擴充功能。{nord}、{surf} 和 {express} 都有 Chrome、Firefox 和 Edge 的擴充功能，"
            "包含在與電視 App 相同的訂閱裡。先在擴充功能裡選國家，再開啟 {web}。",
    pc_know_t="值得知道：",
    pc_know=["<b>瀏覽器的 VPN 只在那個瀏覽器裡有效。</b>它不會影響 Android TV、Google TV 或 Fire TV 上的 Ralenti App，"
             "也不會影響 Samsung 或 LG 電視的瀏覽器。電視請見「{tv}」。",
             "換了國家之後，請<b>關閉再重新開啟 {web}</b>，精華清單才會更新。"])

HOW = dict(
    how_t="在家裡是怎麼運作的",
    how1="在網路上，每台裝置都帶著一個由路由器分配的 <b>IP 位址</b>對外連線。YouTube 就是從它判斷你在哪個國家。"
         "VPN 會讓你的連線經過你所選國家的伺服器：YouTube 看到的是那台伺服器的位址，算的就是那個國家。",
    how_by="哪些流量會經過 VPN，取決於你在哪裡開啟它：",
    how_cols=("在哪裡開啟", "哪些流量經過 VPN", "其餘的"),
    how_rows=[("<b>瀏覽器的擴充功能</b>（Chrome、Firefox、Edge）", "只有那個瀏覽器，包含它所有的分頁",
               "其他瀏覽器、App 和其他裝置仍使用你原本的位址"),
              ("<b>安裝在裝置上的 App</b>（電腦、手機、Android TV、Fire TV）",
               "整台裝置：瀏覽器和 App", "家裡的其他裝置仍使用你原本的位址"),
              ("<b>路由器</b>（或允許這麼做的網路數據機）",
               "家裡所有的網路流量：每一台連上它的裝置，連沒有 VPN App 的 Samsung 或 LG 電視也算",
               "沒有：全家都從你選的國家對外連線")],
    how_r_t="對 Ralenti 來說：",
    how_r=["<b>在電腦上，用 {web}：</b>擴充功能就夠了。",
           "<b>在 Android TV、Google TV 或 Fire TV 上：</b>把 VPN 的 App 裝在電視本身。手機或電腦上的 VPN 對電視沒有任何作用。",
           "<b>在 Samsung 或 LG 電視上：</b>它們沒有 VPN App。解法是把 VPN 裝在路由器上：電視不用任何設定就會經過它，"
           "家裡其他裝置也一樣。另一個方法是接上一台 Android TV 或 Fire TV 盒子，把 VPN 裝在上面。"],
    how_know=["<b>隱藏了什麼：</b>你的位址，也就是你的國家，你造訪的網站看不到。你的網路業者看得出你在用 VPN，但看不到你在看什麼。",
              "<b>不會改變的：</b>你的 YouTube 或 Google 帳號維持不變。VPN 只解開那些取決於連線國家的內容。",
              "<b>速度：</b>伺服器越近越快。連到鄰近國家幾乎感覺不出差別；連到美國，影片可能要多等一下才開始播放。",
              "<b>裝在路由器上，一切都受影響：</b>全家都換了國家，包括會顯示在地內容的服務（天氣、電視回放、網路銀行）。"
              "許多 VPN App 可以讓部分 App 或網站不走 VPN；在路由器上，這種功能比較少見。"])

EXTRA = dict(
    title="VPN 在家裡怎麼運作：瀏覽器、裝置或路由器",
    description="在不同地方開啟 VPN 時，哪些流量會經過它、什麼會洩漏你真正的國家、實用的設定，以及把 VPN 裝在路由器上，用來看比賽精華。",
    h1="VPN 怎麼運作，<em>在家裡</em>",
    link="技術上是怎麼運作的：瀏覽器、裝置或路由器",
    back="VPN 指南",
    leak_t="什麼會洩漏你真正的國家",
    leak=["<b>DNS 洩漏。</b>開啟網站之前，裝置會先向一本「電話簿」，也就是 DNS，查詢網站的位址，通常是問你的路由器。"
          "如果這個查詢沒有經過 VPN，你的網路業者就看得到。好的 VPN App 會強制使用自己的 DNS；這個選項常叫做「DNS 洩漏保護」。",
          "<b>瀏覽器裡的 WebRTC。</b>這項視訊通話技術可能洩漏你真正的位址，即使裝了 VPN 擴充功能也一樣。"
          "可靠的擴充功能會封鎖它；請確認這個選項已開啟。",
          "<b>IPv6。</b>如果你的路由器分配 IPv6 位址，而 VPN 只處理 IPv4，部分流量可能不經過 VPN 就出去了。"
          "大多數 VPN App 會封鎖 IPv6，或讓它也走通道。",
          "<b>裝置的定位。</b>手機也可能透過 GPS 提供位置。就影片而言，YouTube 主要還是看連線的位址。"],
    set_t="實用的設定",
    set=["<b>通訊協定。</b>WireGuard（NordVPN 稱為 NordLynx）和 ExpressVPN 的 Lightway 速度最快，最適合看影片。"
         "OpenVPN 比較舊、比較慢，但幾乎所有路由器都能用。",
         "<b>Kill switch（終止開關）。</b>VPN 一中斷，它就切斷網路，不讓任何流量帶著你真正的位址出去。",
         "<b>分割通道（split tunnelling）。</b>讓你選擇哪些 App 走 VPN：例如 Ralenti 走義大利，網路銀行和電視回放走你自己的國家。",
         "<b>Smart DNS，</b>有些 VPN 會提供。它不會改變你的位址：只把服務事先安排好的某些網站，導到它在另一個國家的伺服器。"
         "它可以設定在 Samsung 或 LG 電視上，速度也快，但<b>只有在服務涵蓋 YouTube 時才解得開 YouTube，而這很少見。</b>"
         "訂閱前請先確認；否則請改用路由器上的 VPN。如果可行，請在 Ralenti 裡手動設定國家（設定 › 國家）：Ralenti 本身看到的仍是你真正的連線。"],
    rt_t="路由器上的 VPN，實際做法",
    rt=["<b>網路業者提供的數據機</b>通常不能當 VPN 用戶端。這時可以在它後面接一台支援 WireGuard 或 OpenVPN 的路由器"
        "（Asus、GL.iNet、執行 OpenWrt 的路由器），再讓裝置連上這台路由器的 Wi-Fi。",
        "<b>家裡兩個 Wi-Fi 網路：</b>業者的那個從你自己的國家對外連線，VPN 路由器的那個從你選的國家對外連線。"
        "想看什麼，就把電視接到對應的那一個。",
        "<b>換國家</b>得進入路由器的設定頁面：沒有 App 那麼方便。",
        "<b>速度</b>取決於路由器的效能：使用 WireGuard 時，近幾年的路由器看 4K 影片綽綽有餘。"])

SCHEMA = dict(
    home="家裡 · 台灣", net="網際網路", box="數據機", router="路由器", srv="VPN 伺服器", vpn="義大利",
    browser="瀏覽器", ext="+ VPN 擴充功能", others="其他 App", atv="Android TV", app="+ VPN App",
    phone="手機", computer="電腦", samsung="Samsung / LG 電視", plus="+ VPN",
    r1=("瀏覽器：義大利", "其餘：台灣"), r2=("電視：義大利", "手機：台灣"), r3=("全家：", "義大利"),
    legend="綠色粗線：經過 VPN 的流量。灰色虛線：一般連線。",
    d=[("瀏覽器的擴充功能",
        "只有這個瀏覽器經過義大利。電腦的其他部分和其他裝置都留在台灣。",
        "使用 VPN 擴充功能時，只有瀏覽器經過義大利的伺服器；其餘的從路由器對外連線，在台灣"),
       ("裝置上的 VPN App",
        "整台電視都經過義大利，包含各個 App。沒有 VPN 的手機留在台灣。",
        "把 VPN App 裝在 Android TV 上時，整台電視都經過義大利的伺服器；手機從路由器對外連線，在台灣"),
       ("路由器上的 VPN",
        "全家都經過義大利，連沒有 VPN App 的 Samsung 或 LG 電視也是。",
        "把 VPN 裝在路由器上時，家裡每一台裝置都經過義大利的伺服器")])

# « in <country> », and the countries' names (countries.json has no Chinese: these are the site's thirty).
COUNTRIES = {"FR": "法國", "BE": "比利時", "CH": "瑞士", "LU": "盧森堡", "MC": "摩納哥", "CA": "加拿大", "US": "美國", "GB": "英國",
             "IE": "愛爾蘭", "DE": "德國", "AT": "奧地利", "ES": "西班牙", "PT": "葡萄牙", "IT": "義大利", "NL": "荷蘭", "BR": "巴西",
             "MX": "墨西哥", "AR": "阿根廷", "MA": "摩洛哥", "DZ": "阿爾及利亞", "TN": "突尼西亞", "SN": "塞內加爾", "CI": "象牙海岸",
             "JP": "日本", "TH": "泰國", "VN": "越南", "TR": "土耳其", "GR": "希臘", "SA": "沙烏地阿拉伯", "AU": "澳洲"}
IN = {c: "在" + n for c, n in COUNTRIES.items()}
HOME = "TW"   # not one of the thirty: the guide's « today » line falls back as vpn.py decides
FROM_PRICE = "VPN 訂閱每月 {p} 起"
