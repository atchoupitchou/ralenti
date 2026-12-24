"""The national cups' pages (ux/maquettes/coupes, validated by the user on 19 Dec 2026): their names and
the words of their pages, in the site's fourteen languages. The rounds' names are the app's (strings.xml,
stage_last_64…), kept the same here."""

CUPS = ("cdf", "facup", "carabao", "copadelrey", "coppaitalia", "pokal")

# French: the name, its article (matches.LEAGUES)
FR_NAMES = {"cdf": ("Coupe de France", "la "), "facup": ("FA Cup", "la "), "carabao": ("Carabao Cup", "la "),
            "copadelrey": ("Coupe du Roi", "la "), "coppaitalia": ("Coupe d’Italie", "la "), "pokal": ("Coupe d’Allemagne", "la ")}
_OWN = {"cdf": "Coupe de France", "facup": "FA Cup", "carabao": "Carabao Cup", "copadelrey": "Copa del Rey",
        "coppaitalia": "Coppa Italia", "pokal": "DFB-Pokal"}
_ART = {"en": "the ", "es": "la ", "pt": "a ", "pt-br": "a ", "de": "der ", "it": "la ", "nl": "de "}
# language -> cup -> (name, the name with its article, as matches.league_names): the cups keep their own names
NAMES = {lang: {cup: (n, _ART.get(lang, "") + n) for cup, n in _OWN.items()}
         for lang in ("en", "es", "pt", "pt-br", "de", "it", "nl", "tr", "ja", "th", "vi", "el", "ar")}
NAMES["de"].update({"cdf": ("Coupe de France", "der Coupe de France"), "carabao": ("Carabao Cup", "des Carabao Cup"),
                    "facup": ("FA Cup", "des FA Cup"), "copadelrey": ("Copa del Rey", "der Copa del Rey"),
                    "coppaitalia": ("Coppa Italia", "der Coppa Italia"), "pokal": ("DFB-Pokal", "des DFB-Pokals")})
for _l, _a in (("en", "the "), ("es", "la "), ("pt", "a "), ("pt-br", "a "), ("it", "la "), ("nl", "de ")):
    NAMES[_l]["pokal"] = ("DFB-Pokal", _a + "DFB-Pokal")
NAMES["es"]["pokal"] = ("Copa de Alemania", "la Copa de Alemania")
NAMES["pt"]["pokal"] = ("Taça da Alemanha", "a Taça da Alemanha")
NAMES["pt-br"]["pokal"] = ("Copa da Alemanha", "a Copa da Alemanha")
NAMES["it"]["pokal"] = ("Coppa di Germania", "la Coppa di Germania")
NAMES["pt"]["copadelrey"] = ("Taça do Rei", "a Taça do Rei")
NAMES["pt"]["coppaitalia"] = ("Taça de Itália", "a Taça de Itália")
NAMES["pt"]["cdf"] = ("Taça de França", "a Taça de França")
NAMES["pt-br"]["copadelrey"] = ("Copa do Rei", "a Copa do Rei")
NAMES["pt-br"]["coppaitalia"] = ("Copa da Itália", "a Copa da Itália")
NAMES["pt-br"]["cdf"] = ("Copa da França", "a Copa da França")
NAMES["it"].update({"cdf": ("Coppa di Francia", "la Coppa di Francia"), "copadelrey": ("Coppa del Re", "la Coppa del Re")})
NAMES["es"]["cdf"] = ("Copa de Francia", "la Copa de Francia")
NAMES["es"]["coppaitalia"] = ("Copa de Italia", "la Copa de Italia")
# Arabic names the cups as it names the leagues (UX, 19 Dec 2026); Thai sets a Latin name off with spaces
# (« ไฮไลท์ Coupe de France ทั้งหมด », its sentences glue {the} to the words around).
NAMES["ar"] = {cup: (n, n) for cup, n in {"cdf": "كأس فرنسا", "facup": "كأس الاتحاد الإنجليزي", "carabao": "كأس كاراباو",
                                          "copadelrey": "كأس الملك", "coppaitalia": "كأس إيطاليا", "pokal": "كأس ألمانيا"}.items()}
NAMES["th"] = {cup: (n, f" {n} ") for cup, n in _OWN.items()}
# Traditional Chinese: the cups' usual names in Taiwan (a native reader reviews them).
NAMES["zh-hant"] = {cup: (n, n) for cup, n in {"cdf": "法國盃", "facup": "英格蘭足總盃", "carabao": "英格蘭聯賽盃",
                                               "copadelrey": "西班牙國王盃", "coppaitalia": "義大利盃", "pokal": "德國盃"}.items()}
# Indonesian: the cups as Indonesia's sports pages name them (« Piala FA », « Piala Liga Inggris », « Coppa Italia »).
NAMES["id"] = {cup: (n, n) for cup, n in {"cdf": "Piala Prancis", "facup": "Piala FA", "carabao": "Piala Liga Inggris",
                                          "copadelrey": "Copa del Rey", "coppaitalia": "Coppa Italia", "pokal": "DFB-Pokal"}.items()}

# The names a reader may type in Explorer's finder, whatever the page's language.
OTHER = {"cdf": ["Coupe de France", "French Cup"], "facup": ["FA Cup", "Coupe d’Angleterre"],
         "carabao": ["Carabao Cup", "EFL Cup", "League Cup", "Coupe de la Ligue anglaise"],
         "copadelrey": ["Copa del Rey", "Coupe du Roi"], "coppaitalia": ["Coppa Italia", "Coupe d’Italie"],
         "pokal": ["DFB-Pokal", "Pokal", "Coupe d’Allemagne", "German Cup"]}

# stage -> its name; n: « {n}e tour »; one: the first round
STAGES = {
    "fr": {"LAST_64": "32es de finale", "LAST_32": "16es de finale", "PRELIMINARY": "Tour préliminaire", "n": "{n}e tour", "one": "1er tour"},
    "en": {"LAST_64": "Round of 64", "LAST_32": "Round of 32", "PRELIMINARY": "Preliminary round", "n": "Round {n}", "one": "Round 1"},
    "es": {"LAST_64": "Treintaidosavos de final", "LAST_32": "Dieciseisavos de final", "PRELIMINARY": "Ronda preliminar", "n": "Ronda {n}", "one": "Ronda 1"},
    "pt": {"LAST_64": "32 avos de final", "LAST_32": "16 avos de final", "PRELIMINARY": "Ronda preliminar", "n": "Ronda {n}", "one": "Ronda 1"},
    "pt-br": {"LAST_64": "32 avos de final", "LAST_32": "16 avos de final", "PRELIMINARY": "Fase preliminar", "n": "Fase {n}", "one": "Fase 1"},
    "de": {"LAST_64": "Runde der letzten 64", "LAST_32": "Sechzehntelfinale", "PRELIMINARY": "Vorrunde", "n": "{n}. Runde", "one": "1. Runde"},
    "it": {"LAST_64": "Trentaduesimi di finale", "LAST_32": "Sedicesimi di finale", "PRELIMINARY": "Turno preliminare", "n": "Turno {n}", "one": "Turno 1"},
    "nl": {"LAST_64": "Laatste 64", "LAST_32": "Laatste 32", "PRELIMINARY": "Voorronde", "n": "Ronde {n}", "one": "Ronde 1"},
    "tr": {"LAST_64": "Son 64", "LAST_32": "Son 32", "PRELIMINARY": "Ön eleme turu", "n": "{n}. tur", "one": "1. tur"},
    "ja": {"LAST_64": "ラウンド64", "LAST_32": "ラウンド32", "PRELIMINARY": "予備予選", "n": "{n}回戦", "one": "1回戦"},
    # « 第七輪 » for a cup's round, in Chinese numerals: « 第7輪 » is a league's matchday (match_texts), and the two
    # labels must differ (matches.CUP_LABELS)
    "zh-hant": {"LAST_64": "64強", "LAST_32": "32強", "PRELIMINARY": "資格賽", "n": "盃賽第{n}輪", "one": "第一輪",
                **{f"ROUND_{i}": f"第{c}輪" for i, c in enumerate("一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四".split(), 1)}},
    "th": {"LAST_64": "รอบ 64 ทีม", "LAST_32": "รอบ 32 ทีม", "PRELIMINARY": "รอบคัดเลือก", "n": "รอบที่ {n}", "one": "รอบที่ 1"},
    "vi": {"LAST_64": "Vòng 1/32", "LAST_32": "Vòng 1/16", "PRELIMINARY": "Vòng sơ loại", "n": "Vòng {n}", "one": "Vòng 1"},
    # « Babak 7 » for a cup's round: « Pekan ke-7 » is a league's matchday (match_texts), and the two labels differ
    "id": {"LAST_64": "Babak 64 besar", "LAST_32": "Babak 32 besar", "PRELIMINARY": "Babak pendahuluan", "n": "Babak {n}", "one": "Babak 1"},
    "el": {"LAST_64": "Φάση των 64", "LAST_32": "Φάση των 32", "PRELIMINARY": "Προκριματικός γύρος", "n": "Γύρος {n}", "one": "Γύρος 1"},
    "ar": {"LAST_64": "دور الـ64", "LAST_32": "دور الـ32", "PRELIMINARY": "الدور التمهيدي", "n": "الدور {n}", "one": "الدور 1"},
}
# The strip's cards and the bracket's columns: the short names (« 32es », « Quarts »)
SHORT = {
    "fr": {"LAST_64": "32es", "LAST_32": "16es", "LAST_16": "8es", "QUARTER_FINALS": "Quarts", "SEMI_FINALS": "Demies", "FINAL": "Finale"},
}

W = {
    "fr": {"group": "Coupes nationales", "rounds": "Les tours", "bracket": "Le tableau final", "from16": "dès les 8es",
           "upset": "Exploit :", "pens": "{a}-{b} t.a.b.", "aet": "a.p.",
           "through": "{team} qualifié", "through_pens": "{team} qualifié aux tirs au but ({a}-{b})",
           "through_aet": "{team} qualifié après prolongation", "champion": "{team} remporte {the}",
           "through_agg": "{team} qualifié, {a}-{b} sur les deux matchs",
           "leg1": "Match aller", "leg2": "Match retour", "two_clubs": "Les deux clubs", "next_round": "Tour suivant",
           "legend": "De gauche à droite. Chaque match mène à sa page et à ses résumés. Le vainqueur est en blanc ; "
                     "un match pas encore tiré au sort reste en pointillés.",
           "bracket_later": "Le tableau final s’affichera à partir des huitièmes de finale.",
           "early": "Dans les premiers tours, seuls les matchs des clubs de nos championnats sont montrés.",
           "desc": "Les résumés de chaque match {of}, tour par tour, avec toutes leurs versions, le tableau final "
                   "et celles qui passent en France.",
           "level": "{n}e division"},
    "en": {"group": "National cups", "rounds": "Rounds", "bracket": "Final bracket", "from16": "from the last 16",
           "upset": "Upset:", "pens": "{a}-{b} pens", "aet": "a.e.t.",
           "through": "{team} go through", "through_pens": "{team} go through on penalties ({a}-{b})",
           "through_aet": "{team} go through after extra time", "champion": "{team} win {the}",
           "through_agg": "{team} go through, {a}-{b} on aggregate",
           "leg1": "First leg", "leg2": "Second leg", "two_clubs": "The two clubs", "next_round": "Next round",
           "legend": "Left to right. Each tie links to its page and its highlights. The winner is in white; "
                     "a tie not drawn yet stays dashed.",
           "bracket_later": "The final bracket will show from the round of 16.",
           "early": "In the early rounds, only the ties of clubs from our leagues are shown.",
           "desc": "Highlights of every {name} tie, round by round, with all their versions and the final bracket.",
           "level": "tier {n}"},
    "es": {"group": "Copas nacionales", "rounds": "Las rondas", "bracket": "El cuadro final", "from16": "desde octavos",
           "upset": "Sorpresa:", "pens": "{a}-{b} pen.", "aet": "pró.",
           "through": "{team} se clasifica", "through_pens": "{team} se clasifica en los penaltis ({a}-{b})",
           "through_aet": "{team} se clasifica tras la prórroga", "champion": "{team} gana {the}",
           "through_agg": "{team} se clasifica, {a}-{b} en el global",
           "leg1": "Partido de ida", "leg2": "Partido de vuelta", "two_clubs": "Los dos clubes", "next_round": "Siguiente ronda",
           "legend": "De izquierda a derecha. Cada partido lleva a su página y a sus resúmenes. El ganador va en blanco; "
                     "un cruce aún sin sortear queda en línea discontinua.",
           "bracket_later": "El cuadro final se mostrará a partir de los octavos de final.",
           "early": "En las primeras rondas solo se muestran los partidos de los clubes de nuestras ligas.",
           "desc": "Los resúmenes de cada partido de {the}, ronda a ronda, con todas sus versiones y el cuadro final.",
           "level": "{n}.ª división"},
    "pt": {"group": "Taças nacionais", "rounds": "As rondas", "bracket": "O quadro final", "from16": "desde os oitavos",
           "upset": "Surpresa:", "pens": "{a}-{b} g.p.", "aet": "a.p.",
           "through": "{team} segue em frente", "through_pens": "{team} segue em frente nos penáltis ({a}-{b})",
           "through_aet": "{team} segue em frente após prolongamento", "champion": "{team} vence {the}",
           "through_agg": "{team} segue em frente, {a}-{b} no conjunto das duas mãos",
           "leg1": "Primeira mão", "leg2": "Segunda mão", "two_clubs": "Os dois clubes", "next_round": "Ronda seguinte",
           "legend": "Da esquerda para a direita. Cada jogo leva à sua página e aos seus resumos. O vencedor fica a branco; "
                     "um jogo ainda por sortear fica a tracejado.",
           "bracket_later": "O quadro final aparece a partir dos oitavos de final.",
           "early": "Nas primeiras rondas só aparecem os jogos dos clubes das nossas ligas.",
           "desc": "Os resumos de cada jogo de {the}, ronda a ronda, com todas as versões e o quadro final.",
           "level": "{n}.ª divisão"},
    "pt-br": {"group": "Copas nacionais", "rounds": "As fases", "bracket": "O chaveamento", "from16": "a partir das oitavas",
              "upset": "Zebra:", "pens": "{a}-{b} pên.", "aet": "prorr.",
              "through": "{team} avança", "through_pens": "{team} avança nos pênaltis ({a}-{b})",
              "through_aet": "{team} avança na prorrogação", "champion": "{team} conquista {the}",
              "through_agg": "{team} avança, {a}-{b} no placar agregado",
           "leg1": "Jogo de ida", "leg2": "Jogo de volta", "two_clubs": "Os dois clubes", "next_round": "Próxima fase",
              "legend": "Da esquerda para a direita. Cada jogo leva à sua página e aos melhores momentos. O vencedor fica em branco; "
                        "um confronto ainda não sorteado fica tracejado.",
              "bracket_later": "O chaveamento aparece a partir das oitavas de final.",
              "early": "Nas primeiras rondas só aparecem os jogos dos clubes das nossas ligas.",
              "desc": "Os melhores momentos de cada jogo de {the}, fase a fase, com todas as versões e o chaveamento.",
              "level": "{n}ª divisão"},
    "de": {"group": "Nationale Pokale", "rounds": "Die Runden", "bracket": "Der Turnierbaum", "from16": "ab dem Achtelfinale",
           "upset": "Überraschung:", "pens": "{a}:{b} i. E.", "aet": "n. V.",
           "through": "{team} ist weiter", "through_pens": "{team} ist im Elfmeterschießen weiter ({a}:{b})",
           "through_aet": "{team} ist nach Verlängerung weiter", "champion": "{team} gewinnt den Pokal",
           "through_agg": "{team} ist weiter, {a}:{b} nach Hin- und Rückspiel",
           "leg1": "Hinspiel", "leg2": "Rückspiel", "two_clubs": "Die beiden Klubs", "next_round": "Nächste Runde",
           "legend": "Von links nach rechts. Jedes Spiel führt zu seiner Seite und seinen Highlights. Der Sieger steht in Weiß; "
                     "eine noch nicht ausgeloste Partie bleibt gestrichelt.",
           "bracket_later": "Der Turnierbaum erscheint ab dem Achtelfinale.",
           "early": "In den ersten Runden werden nur die Spiele der Klubs unserer Ligen gezeigt.",
           "desc": "Die Highlights jedes Spiels {the}, Runde für Runde, mit allen Versionen und dem Turnierbaum.",
           "level": "{n}. Liga"},
    "it": {"group": "Coppe nazionali", "rounds": "I turni", "bracket": "Il tabellone", "from16": "dagli ottavi",
           "upset": "Impresa:", "pens": "{a}-{b} d.c.r.", "aet": "d.t.s.",
           "through": "{team} passa il turno", "through_pens": "{team} passa ai rigori ({a}-{b})",
           "through_aet": "{team} passa dopo i supplementari", "champion": "{team} vince {the}",
           "through_agg": "{team} passa il turno, {a}-{b} tra andata e ritorno",
           "leg1": "Andata", "leg2": "Ritorno", "two_clubs": "Le due squadre", "next_round": "Turno successivo",
           "legend": "Da sinistra a destra. Ogni partita porta alla sua pagina e ai suoi highlights. Il vincitore è in bianco; "
                     "una sfida non ancora sorteggiata resta tratteggiata.",
           "bracket_later": "Il tabellone comparirà dagli ottavi di finale.",
           "early": "Nei primi turni sono mostrate solo le partite dei club dei nostri campionati.",
           "desc": "Gli highlights di ogni partita di {the}, turno per turno, con tutte le versioni e il tabellone.",
           "level": "{n}ª divisione"},
    "nl": {"group": "Nationale bekers", "rounds": "De rondes", "bracket": "Het eindschema", "from16": "vanaf de achtste finales",
           "upset": "Stunt:", "pens": "{a}-{b} n.s.", "aet": "n.v.",
           "through": "{team} gaat door", "through_pens": "{team} gaat door na strafschoppen ({a}-{b})",
           "through_aet": "{team} gaat door na verlenging", "champion": "{team} wint {the}",
           "through_agg": "{team} gaat door, {a}-{b} over twee wedstrijden",
           "leg1": "Heenwedstrijd", "leg2": "Terugwedstrijd", "two_clubs": "De twee clubs", "next_round": "Volgende ronde",
           "legend": "Van links naar rechts. Elke wedstrijd leidt naar zijn pagina en samenvattingen. De winnaar staat in het wit; "
                     "een nog niet gelote wedstrijd blijft gestippeld.",
           "bracket_later": "Het eindschema verschijnt vanaf de achtste finales.",
           "early": "In de eerste rondes worden alleen de wedstrijden van clubs uit onze competities getoond.",
           "desc": "De samenvattingen van elke wedstrijd van {the}, ronde per ronde, met alle versies en het eindschema.",
           "level": "niveau {n}"},
    "tr": {"group": "Ulusal kupalar", "rounds": "Turlar", "bracket": "Final tablosu", "from16": "son 16’dan itibaren",
           "upset": "Sürpriz:", "pens": "{a}-{b} pen.", "aet": "uz.",
           "through": "{team} tur atladı", "through_pens": "{team} penaltılarla tur atladı ({a}-{b})",
           "through_aet": "{team} uzatmalarda tur atladı", "champion": "{team} kupayı kazandı",
           "through_agg": "{team} tur atladı, iki maçın toplamı {a}-{b}",
           "leg1": "İlk maç", "leg2": "Rövanş", "two_clubs": "İki kulüp", "next_round": "Sonraki tur",
           "legend": "Soldan sağa. Her maç kendi sayfasına ve özetlerine gider. Kazanan beyaz yazılır; "
                     "kurası çekilmemiş eşleşme kesik çizgili kalır.",
           "bracket_later": "Final tablosu son 16 turundan itibaren görünür.",
           "early": "İlk turlarda yalnızca liglerimizdeki kulüplerin maçları gösterilir.",
           "desc": "{name} maçlarının özetleri, tur tur, tüm sürümleri ve final tablosuyla.",
           "level": "{n}. lig"},
    "ja": {"group": "国内カップ戦", "rounds": "ラウンド別", "bracket": "決勝トーナメント表", "from16": "ラウンド16から",
           "upset": "番狂わせ：", "pens": "PK {a}-{b}", "aet": "延長",
           "through": "{team}が勝ち抜け", "through_pens": "{team}がPK戦で勝ち抜け（{a}-{b}）",
           "through_aet": "{team}が延長で勝ち抜け", "champion": "{team}が優勝",
           "through_agg": "{team}が勝ち抜け（2試合合計 {a}-{b}）",
           "leg1": "第1戦", "leg2": "第2戦", "two_clubs": "両クラブ", "next_round": "次のラウンド",
           "legend": "左から右へ。各試合からその試合のページとハイライトへ。勝者は白、抽選前の対戦は点線で表示します。",
           "bracket_later": "トーナメント表はラウンド16から表示されます。",
           "early": "序盤のラウンドは、掲載リーグのクラブの試合のみ表示します。",
           "desc": "{name}の全試合ハイライトをラウンド別に。全バージョンとトーナメント表つき。",
           "level": "{n}部"},
    "th": {"group": "ฟุตบอลถ้วยในประเทศ", "rounds": "แต่ละรอบ", "bracket": "สายการแข่งขัน", "from16": "ตั้งแต่รอบ 16 ทีม",
           "upset": "พลิกล็อก:", "pens": "จุดโทษ {a}-{b}", "aet": "ต่อเวลา",
           "through": "{team} เข้ารอบ", "through_pens": "{team} เข้ารอบด้วยการดวลจุดโทษ ({a}-{b})",
           "through_aet": "{team} เข้ารอบหลังต่อเวลาพิเศษ", "champion": "{team} คว้าแชมป์",
           "through_agg": "{team} เข้ารอบ สกอร์รวมสองนัด {a}-{b}",
           "leg1": "นัดแรก", "leg2": "นัดที่สอง", "two_clubs": "สองสโมสร", "next_round": "รอบต่อไป",
           "legend": "จากซ้ายไปขวา แต่ละคู่ลิงก์ไปยังหน้าของแมตช์และไฮไลท์ ผู้ชนะเป็นสีขาว คู่ที่ยังไม่จับสลากเป็นเส้นประ",
           "bracket_later": "สายการแข่งขันจะแสดงตั้งแต่รอบ 16 ทีม",
           "early": "ในรอบแรก ๆ แสดงเฉพาะแมตช์ของสโมสรในลีกของเรา",
           "desc": "ไฮไลท์ทุกแมตช์ของ {name} แยกตามรอบ พร้อมทุกเวอร์ชันและสายการแข่งขัน",
           "level": "ดิวิชัน {n}"},
    "vi": {"group": "Cúp quốc gia", "rounds": "Các vòng", "bracket": "Nhánh đấu", "from16": "từ vòng 1/8",
           "upset": "Địa chấn:", "pens": "{a}-{b} luân lưu", "aet": "h.p.",
           "through": "{team} đi tiếp", "through_pens": "{team} đi tiếp sau loạt luân lưu ({a}-{b})",
           "through_aet": "{team} đi tiếp sau hiệp phụ", "champion": "{team} vô địch",
           "through_agg": "{team} đi tiếp, tổng tỷ số hai lượt {a}-{b}",
           "leg1": "Lượt đi", "leg2": "Lượt về", "two_clubs": "Hai câu lạc bộ", "next_round": "Vòng tiếp theo",
           "legend": "Từ trái sang phải. Mỗi trận dẫn tới trang và highlights của trận đó. Đội thắng màu trắng; "
                     "cặp đấu chưa bốc thăm để nét đứt.",
           "bracket_later": "Nhánh đấu sẽ hiển thị từ vòng 1/8.",
           "early": "Ở các vòng đầu, chỉ hiển thị các trận của câu lạc bộ thuộc các giải của chúng tôi.",
           "desc": "Highlights mọi trận {name}, theo từng vòng, với mọi phiên bản và nhánh đấu.",
           "level": "hạng {n}"},
    "el": {"group": "Εθνικά κύπελλα", "rounds": "Οι γύροι", "bracket": "Το ταμπλό", "from16": "από τη φάση των 16",
           "upset": "Έκπληξη:", "pens": "{a}-{b} πέν.", "aet": "παρ.",
           "through": "Πρόκριση για {team}", "through_pens": "Πρόκριση για {team} στα πέναλτι ({a}-{b})",
           "through_aet": "Πρόκριση για {team} στην παράταση", "champion": "Κυπελλούχος: {team}",
           "through_agg": "Πρόκριση για {team}, {a}-{b} συνολικά",
           "leg1": "Πρώτος αγώνας", "leg2": "Επαναληπτικός", "two_clubs": "Οι δύο ομάδες", "next_round": "Επόμενος γύρος",
           "legend": "Από αριστερά προς τα δεξιά. Κάθε αγώνας οδηγεί στη σελίδα και στα στιγμιότυπά του. Ο νικητής είναι με λευκό· "
                     "ζευγάρι που δεν έχει κληρωθεί μένει με διακεκομμένη γραμμή.",
           "bracket_later": "Το ταμπλό θα εμφανιστεί από τη φάση των 16.",
           "early": "Στους πρώτους γύρους εμφανίζονται μόνο οι αγώνες ομάδων των πρωταθλημάτων μας.",
           "desc": "Τα στιγμιότυπα κάθε αγώνα {name}, γύρο προς γύρο, με όλες τις εκδοχές και το ταμπλό.",
           "level": "{n}η κατηγορία"},
    "ar": {"group": "الكؤوس المحلية", "rounds": "الأدوار", "bracket": "جدول الأدوار النهائية", "from16": "من دور الـ16",
           "upset": "مفاجأة:", "pens": "{a}-{b} ر.ت.", "aet": "وقت إضافي",
           "through": "تأهّل {team}", "through_pens": "تأهّل {team} بركلات الترجيح ({a}-{b})",
           "through_aet": "تأهّل {team} بعد الوقت الإضافي", "champion": "{team} بطل الكأس",
           "through_agg": "تأهّل {team}، {a}-{b} في مجموع المباراتين",
           "leg1": "مباراة الذهاب", "leg2": "مباراة الإياب", "two_clubs": "الناديان", "next_round": "الدور التالي",
           "legend": "من اليمين إلى اليسار. كل مباراة تقود إلى صفحتها وملخصاتها. الفائز بالأبيض؛ "
                     "والمواجهة التي لم تُسحب قرعتها بعد تبقى بخط متقطع.",
           "bracket_later": "يظهر الجدول ابتداءً من دور الـ16.",
           "early": "في الأدوار الأولى تُعرض فقط مباريات أندية دورياتنا.",
           "desc": "ملخصات كل مباراة في {name}، دوراً بدور، مع جميع النسخ وجدول الأدوار النهائية.",
           "level": "الدرجة {n}"},
    "zh-hant": {"group": "各國盃賽", "rounds": "各輪賽事", "bracket": "淘汰賽對戰表", "from16": "16強起",
                "upset": "爆冷：", "pens": "點球 {a}-{b}", "aet": "延長賽",
                "through": "{team} 晉級", "through_pens": "{team} 在點球大戰中晉級（{a}-{b}）",
                "through_aet": "{team} 在延長賽後晉級", "champion": "{team} 奪冠",
                "through_agg": "{team} 晉級，兩回合總比分 {a}-{b}",
                "leg1": "首回合", "leg2": "次回合", "two_clubs": "兩支球隊", "next_round": "下一輪",
                "legend": "由左至右。每場比賽都連到它的頁面與精華。勝隊以白色顯示；尚未抽籤的對戰以虛線表示。",
                "bracket_later": "對戰表從16強起顯示。",
                "early": "前幾輪只顯示我們收錄的聯賽球隊的比賽。",
                "desc": "{name}每場比賽的精華，逐輪整理，附所有版本與淘汰賽對戰表。",
                "level": "第{n}級聯賽"},
    "id": {"group": "Piala nasional", "rounds": "Babak", "bracket": "Bagan fase akhir", "from16": "mulai 16 besar",
           "upset": "Kejutan:", "pens": "{a}-{b} adu penalti", "aet": "p.w.",
           "through": "{team} lolos", "through_pens": "{team} lolos lewat adu penalti ({a}-{b})",
           "through_aet": "{team} lolos setelah perpanjangan waktu", "champion": "{team} juara {the}",
           "through_agg": "{team} lolos, agregat {a}-{b}",
           "leg1": "Leg pertama", "leg2": "Leg kedua", "two_clubs": "Kedua klub", "next_round": "Babak berikutnya",
           "legend": "Dari kiri ke kanan. Tiap laga menuju halamannya dan cuplikannya. Pemenang berwarna putih; "
                     "laga yang belum diundi tetap bergaris putus-putus.",
           "bracket_later": "Bagan fase akhir tampil mulai babak 16 besar.",
           "early": "Di babak-babak awal, hanya laga klub dari liga-liga kami yang ditampilkan.",
           "desc": "Cuplikan tiap pertandingan {name}, babak demi babak, dengan semua versinya dan bagan fase akhir.",
           "level": "kasta {n}"},
}


def w(lang: str, key: str, **kw) -> str:
    return (W.get(lang) or W["en"])[key].format(**kw)


# English keeps each English cup's own words (UX, 19 Dec 2026: « Third round », not « Round of 64 »).
OWN_EN = {"facup": {"ROUND_1": "First round", "ROUND_2": "Second round", "LAST_64": "Third round", "LAST_32": "Fourth round",
                    "LAST_16": "Fifth round"},
          "carabao": {"ROUND_1": "First round", "ROUND_2": "Second round", "LAST_32": "Third round", "LAST_16": "Fourth round"}}


def own(lang: str, code: str, league: str = "") -> str | None:
    return OWN_EN.get(league, {}).get(code) if lang == "en" else None


def stage(lang: str, code: str, league: str = "") -> str | None:
    """A cup round's name: « 32es de finale », « 2e tour »; None for a stage the site already names."""
    if own(lang, code, league):
        return own(lang, code, league)
    t = STAGES.get(lang) or STAGES["en"]
    if code in t:
        return t[code]
    if code.startswith("ROUND_") and code[6:].isdigit():
        n = int(code[6:])
        return t["one"] if n == 1 else t["n"].format(n=n)
    return None
