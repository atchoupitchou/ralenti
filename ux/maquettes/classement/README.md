# Classement sur la page de compétition

Demande de l'orchestre, 22 déc. 2026 (décision de l'utilisateur). Bloc « Classement » sous la journée ouverte des pages /match/<ligue>/, chiffres inventés, source à trouver par le périmètre.

- `gen.py` insère le bloc dans des copies des pages en ligne (`*-live.html`) ; `img/` contient les rendus.
- Page annotée : `index.html`.
- Artefact : https://claude.ai/artifact/K36zUpPmodSvLtEjQ1RhMS

## Décision (22 déc. 2026) et cahier pour la construction

L'utilisateur : « b : le bloc en dessous de la journée affichée. possibilité de le réduire via un clic sur chevron dans la barre "classement", oui affichage G N P sur ordinateur. »

- Place : section `details#classement` entre la journée ouverte et `<div class="olds">`. Ouverte par défaut.
- Barre = `summary` : titre, « après la Ne journée », et, réduite seulement, « En tête : club, N pts ». Chevron rond à droite (› fermé, tourné ⌄ ouvert ; en arabe ‹ et rotation inverse). Choix retenu en stockage local, une seule clé pour toutes les compétitions.
- Colonnes : rang + barre de zone, club (lien page club), J, G N P (ordinateur seulement), +/−, Pts. Téléphone (≤ 760 px) : un seul tableau J +/− Pts ; ordinateur : deux colonnes.
- J d'un club en retard d'un match : en gras. « Ne journée » = nombre de matchs joués par la plupart des clubs.
- Source : « Source : Wikipédia (CC BY-SA) » avec lien vers la table, date « update » de la table (sinon date de dernière modification du modèle). Retard mesuré contre nos calendriers : 1 journée = on l'écrit ; 2 ou plus, ou pas de source = pas de bloc.
- Ligue des champions et coupes d'Europe : phase de ligue (3 zones), puis onglets « Phase de ligue · Tableau final ». Coupes nationales : tableau des coupes déjà validé. NBA, NHL, NFL : par conférence, à la place de « Les 30 franchises », « au 21 déc. ». Tennis, MMA : rien. Applis : rien.
- Textes : tableau des 15 langues dans `index.html` (section 6) ; « journée » reprise des tables des pages de match.

## Textes manquants (demandés par android, 22 déc.)

Ordre : Ligue des champions · LdC, tour préliminaire · Ligue Europa · Ligue Conférence · Barrage (maintien) · Relégation · [coupes d'Europe, phase de ligue] Huitièmes de finale · Barrages · Éliminé · « La {n}e journée n'y est pas encore ».

| Langue | Textes |
|---|---|
| fr | Ligue des champions · LdC, tour préliminaire · Ligue Europa · Ligue Conférence · Barrage · Relégation · Huitièmes de finale · Barrages · Éliminé · La {n}e journée n'y est pas encore |
| en | Champions League · Champions League qualifying · Europa League · Conference League · Play-off · Relegation · Round of 16 · Knockout play-offs · Eliminated · Matchday {n} isn't in yet |
| de | Champions League · CL-Qualifikation · Europa League · Conference League · Relegation · Abstieg · Achtelfinale · Play-offs · Ausgeschieden · Der {n}. Spieltag fehlt noch |
| es | Champions League · Previa de la Champions · Europa League · Conference League · Promoción · Descenso · Octavos de final · Play-off · Eliminado · Aún falta la jornada {n} |
| it | Champions League · Preliminari di Champions · Europa League · Conference League · Spareggio · Retrocessione · Ottavi di finale · Spareggi · Eliminata · Manca ancora la {n}ª giornata |
| pt | Liga dos Campeões · Pré-eliminatória da Liga dos Campeões · Liga Europa · Liga Conferência · Play-off · Despromoção · Oitavos de final · Play-off · Eliminado · A {n}.ª jornada ainda não está incluída |
| pt-BR | Champions League · Qualificatória da Champions · Europa League · Conference League · Repescagem · Rebaixamento · Oitavas de final · Playoffs · Eliminado · A {n}ª rodada ainda não entrou |
| nl | Champions League · CL-voorronde · Europa League · Conference League · Play-offs · Degradatie · Achtste finales · Tussenronde · Uitgeschakeld · Speelronde {n} staat er nog niet in |
| el | Champions League · Προκριματικά Champions League · Europa League · Conference League · Μπαράζ · Υποβιβασμός · Φάση των 16 · Μπαράζ νοκ-άουτ · Αποκλεισμός · Η {n}η αγωνιστική δεν έχει μπει ακόμη |
| tr | Şampiyonlar Ligi · Şampiyonlar Ligi ön eleme · Avrupa Ligi · Konferans Ligi · Play-off · Küme düşme · Son 16 · Play-off turu · Elendi · {n}. hafta henüz eklenmedi |
| ja | チャンピオンズリーグ · CL予選 · ヨーロッパリーグ · カンファレンスリーグ · 入れ替え戦 · 降格 · ラウンド16 · プレーオフ · 敗退 · 第{n}節はまだ反映されていません |
| th | แชมเปียนส์ลีก · รอบคัดเลือกแชมเปียนส์ลีก · ยูโรปาลีก · คอนเฟอเรนซ์ลีก · เพลย์ออฟ · ตกชั้น · รอบ 16 ทีม · รอบเพลย์ออฟ · ตกรอบ · ยังไม่รวมนัดที่ {n} |
| vi | Champions League · Vòng loại Champions League · Europa League · Conference League · Play-off · Xuống hạng · Vòng 16 đội · Vòng play-off · Bị loại · Chưa có vòng {n} |
| ar | دوري أبطال أوروبا · أبطال أوروبا، الدور التمهيدي · الدوري الأوروبي · دوري المؤتمر · الملحق · الهبوط · دور الـ16 · الملحق الإقصائي · خرج · الجولة {n} لم تُضف بعد |
| zh-Hant | 歐洲冠軍聯賽 · 歐冠資格賽 · 歐洲聯賽 · 歐洲協會聯賽 · 附加賽 · 降級 · 十六強 · 淘汰賽附加賽 · 出局 · 第{n}輪尚未納入 |

Pas de relecture native. Si match_texts.py nomme déjà ces compétitions dans une langue, son nom l'emporte sur celui-ci.
