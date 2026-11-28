# -*- coding: utf-8 -*-
"""
TRANG WEB LỊCH SỬ THẾ GIỚI - Streamlit
Chạy:  pip install streamlit requests pandas
       streamlit run app.py

Ảnh minh họa được tải TỰ ĐỘNG từ Wikimedia Commons (kho ảnh mở) theo từ khóa,
nên không cần tải ảnh về máy. Máy cần có kết nối Internet.
"""

import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dòng chảy Lịch sử", page_icon="🏛️", layout="wide")

# ------------------------------------------------------------------
# 1. HÀM TẢI ẢNH TỪ WIKIMEDIA COMMONS
# ------------------------------------------------------------------
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "LichSuStreamlitApp/1.0 (hoc tap; streamlit)"}


@st.cache_data(ttl=60 * 60 * 24, show_spinner=False)
def fetch_images(query: str, limit: int = 6):
    """Tìm ảnh trên Wikimedia Commons, trả về list (url_anh, chu_thich, trang_nguon)."""
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": 6,  # namespace 6 = File
        "gsrlimit": limit + 6,  # lấy dư để lọc
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 900,
    }
    try:
        r = requests.get(API, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        pages = r.json().get("query", {}).get("pages", {})
    except Exception:
        return []

    results = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 0)):
        info = (p.get("imageinfo") or [{}])[0]
        url = info.get("thumburl") or info.get("url")
        if not url or not url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        caption = p["title"].replace("File:", "").rsplit(".", 1)[0].replace("_", " ")
        results.append((url, caption[:110], info.get("descriptionurl", "")))
        if len(results) >= limit:
            break
    return results


def show_gallery(queries, per_query=3, cols=3):
    """Hiển thị lưới ảnh cho một danh sách từ khóa."""
    images = []
    seen = set()
    for q in queries:
        for item in fetch_images(q, per_query):
            if item[0] not in seen:
                seen.add(item[0])
                images.append(item)
    if not images:
        st.warning("Không tải được ảnh (kiểm tra kết nối Internet hoặc thử lại).")
        return
    for i in range(0, len(images), cols):
        row = st.columns(cols)
        for col, (url, cap, src) in zip(row, images[i:i + cols]):
            with col:
                st.image(url, caption=cap, use_container_width=True)
                if src:
                    st.caption(f"[Nguồn / giấy phép]({src})")


# ------------------------------------------------------------------
# 2. DỮ LIỆU LỊCH SỬ
# ------------------------------------------------------------------
ERAS = {
    "🏺 Hy Lạp cổ đại": {
        "period": "khoảng 800 – 146 TCN",
        "summary": (
            "Hy Lạp cổ đại là cái nôi của triết học, dân chủ, kịch nghệ, thể thao và khoa học phương Tây. "
            "Thay vì một quốc gia thống nhất, Hy Lạp gồm hàng trăm thành bang (polis) độc lập, thường xuyên "
            "cạnh tranh nhưng chung ngôn ngữ, tôn giáo và Thế vận hội Olympic."
        ),
        "politics": [
            "**Athens**: phát triển nền dân chủ trực tiếp (từ cải cách của Cleisthenes, khoảng 508 TCN); công dân nam trưởng thành bỏ phiếu ở Hội đồng nhân dân.",
            "**Sparta**: nhà nước quân sự, hai vua cùng trị vì, toàn bộ nam công dân được huấn luyện chiến đấu từ nhỏ.",
            "**Đế quốc Ba Tư (Achaemenid)**: cường quốc phía đông, hai lần xâm lược Hy Lạp.",
            "**Macedon**: dưới Philip II và Alexander Đại đế, thống trị Hy Lạp rồi chinh phục tới tận Ấn Độ.",
            "**Cộng hòa La Mã**: dần mở rộng và sáp nhập Hy Lạp vào năm 146 TCN.",
        ],
        "countries": ["Athens", "Sparta", "Thebes", "Corinth", "Macedon", "Đế quốc Ba Tư", "Cộng hòa La Mã"],
        "life": (
            "Trung tâm đời sống là **agora** (quảng trường - chợ - nơi bàn chính trị). Người Hy Lạp ăn bánh mì, "
            "ô liu, cá, rượu vang pha nước; giới quý tộc có tiệc **symposium**. Phụ nữ Athens ít quyền chính trị; "
            "nô lệ chiếm tỷ lệ đáng kể. Trẻ em nam được học văn thơ, âm nhạc, thể dục. "
            "Thế vận hội Olympia (từ 776 TCN) và các lễ hội tôn giáo gắn kết thế giới Hy Lạp."
        ),
        "weapons": [
            "**Hoplite** – bộ binh nặng, vũ khí chính là giáo *dory*.",
            "**Aspis** – khiên tròn lớn bằng gỗ bọc đồng.",
            "**Phalanx** – đội hình dày đặc, khiên chồng khiên, giáo chĩa ra phía trước.",
            "**Xiphos** – kiếm ngắn dùng khi giáo gãy; **mũ Corinth** và giáp ngực bằng đồng.",
            "**Trireme** – chiến thuyền ba tầng chèo, vũ khí hải chiến then chốt (Salamis).",
        ],
        "art": (
            "Kiến trúc cột đá (Doric, Ionic, Corinthian) với **Parthenon** là đỉnh cao; điêu khắc tìm kiếm "
            "vẻ đẹp lý tưởng của cơ thể; gốm vẽ hình đen/hình đỏ kể thần thoại; **bi kịch và hài kịch** "
            "(Sophocles, Euripides, Aristophanes) ra đời; thơ sử thi của Homer."
        ),
        "conflicts": [
            ("Chiến tranh Hy Lạp - Ba Tư", "499–449 TCN", "Các trận Marathon (490), Thermopylae và Salamis (480), Plataea (479). Liên minh Hy Lạp đẩy lùi Ba Tư."),
            ("Chiến tranh Peloponnese", "431–404 TCN", "Athens (Liên minh Delos) đối đầu Sparta (Liên minh Peloponnese); Sparta thắng nhưng cả Hy Lạp suy yếu."),
            ("Các cuộc chinh phục của Alexander", "336–323 TCN", "Alexander đánh bại Ba Tư, lập đế quốc từ Hy Lạp tới Ai Cập và Ấn Độ."),
        ],
        "timeline": [
            ("776 TCN", "Thế vận hội Olympic đầu tiên (theo truyền thống)"),
            ("508 TCN", "Cải cách dân chủ ở Athens"),
            ("490 TCN", "Trận Marathon"),
            ("447 TCN", "Bắt đầu xây Parthenon"),
            ("431 TCN", "Chiến tranh Peloponnese bùng nổ"),
            ("336 TCN", "Alexander lên ngôi"),
            ("146 TCN", "La Mã chinh phục Hy Lạp"),
        ],
        "places": [("Athens", 37.97, 23.73), ("Sparta", 37.07, 22.43), ("Marathon", 38.15, 23.96),
                   ("Thermopylae", 38.80, 22.54), ("Salamis", 37.96, 23.50), ("Delphi", 38.48, 22.50),
                   ("Olympia", 37.64, 21.63), ("Pella", 40.76, 22.52)],
        "img": {
            "overview": ["Parthenon Athens", "Acropolis of Athens", "ancient Greece"],
            "politics": ["Pericles funeral oration painting", "Alexander the Great mosaic", "ancient Athenian democracy ostracon"],
            "life": ["ancient Greek agora Athens", "ancient Greek symposium vase", "ancient Olympia stadium"],
            "weapons": ["Greek hoplite", "Corinthian helmet", "ancient Greek trireme Olympias"],
            "art": ["ancient Greek amphora black-figure", "Discobolus statue", "ancient Greek theatre Epidaurus"],
            "conflicts": ["Battle of Thermopylae painting", "Battle of Marathon", "Battle of Salamis painting"],
            "maps": ["map ancient Greece city-states", "map Greco-Persian Wars", "map empire of Alexander the Great"],
        },
    },
    "🏛️ La Mã cổ đại": {
        "period": "753 TCN – 476 SCN (Tây La Mã)",
        "summary": (
            "Từ một thành phố nhỏ bên sông Tiber, La Mã trở thành đế quốc bao trùm toàn bộ vùng Địa Trung Hải. "
            "Luật pháp, kỹ thuật xây dựng, đường sá và tiếng Latinh của La Mã để lại di sản sâu sắc cho châu Âu."
        ),
        "politics": [
            "**Vương quốc** (753–509 TCN) → **Cộng hòa** (509–27 TCN) với Viện Nguyên lão và các quan chấp chính.",
            "**Đế quốc** (từ 27 TCN) sau khi Augustus nắm quyền; hoàng đế tập trung quyền lực.",
            "**Carthage**: đối thủ lớn ở Tây Địa Trung Hải; bị tiêu diệt năm 146 TCN.",
            "**Đế quốc Parthia/Ba Tư Sasanid**: đối thủ phía đông.",
            "**Các bộ tộc German, Hung**: sức ép biên giới dẫn tới sụp đổ Tây La Mã (476).",
        ],
        "countries": ["La Mã", "Carthage", "Gaul", "Parthia", "Ai Cập Ptolemy", "Đông La Mã (Byzantine)", "các bộ tộc German"],
        "life": (
            "Người La Mã sống trong thành phố có **nước máy dẫn bằng cống thủy**, nhà tắm công cộng, "
            "đấu trường và chợ (forum). Dân thường ăn bánh mì, cháo lúa, dầu ô liu; người giàu có villa. "
            "Xã hội chia tầng: quý tộc, hiệp sĩ, dân tự do, nô lệ. 'Bánh mì và xiếc' là chính sách xoa dịu dân chúng."
        ),
        "weapons": [
            "**Gladius** – kiếm ngắn đâm chém hiệu quả trong đội hình.",
            "**Pilum** – lao ném hạng nặng làm hỏng khiên địch.",
            "**Scutum** – khiên chữ nhật cong; **lorica segmentata** – giáp lá.",
            "**Quân đoàn (Legion)** – đơn vị kỷ luật, chia thành cohort và centuria.",
            "**Máy bắn đá, nỏ lớn (ballista)**, tháp công thành; **thuyền chiến có móc quạ (corvus)**.",
        ],
        "art": (
            "Kiến trúc dùng **vòm, mái vòm, bê tông La Mã** (Pantheon, Colosseum); tượng chân dung rất chân thực; "
            "tranh tường và **khảm mosaic** ở Pompeii; văn học của Virgil, Ovid, Cicero."
        ),
        "conflicts": [
            ("Các cuộc chiến Punic", "264–146 TCN", "La Mã vs Carthage; Hannibal vượt dãy Alps nhưng cuối cùng Carthage bị phá hủy."),
            ("Chinh phục Gaul", "58–50 TCN", "Julius Caesar đánh bại người Gaul, kết thúc ở trận Alesia."),
            ("Nội chiến cuối thời Cộng hòa", "49–30 TCN", "Caesar, Pompey, Antony, Octavian; mở đường cho Đế quốc."),
            ("Các cuộc xâm nhập 'man di'", "thế kỷ 3–5", "Goth, Vandal, Hung gây sức ép; Rome bị cướp phá năm 410 và 455."),
        ],
        "timeline": [
            ("753 TCN", "Thành lập La Mã (truyền thuyết)"),
            ("509 TCN", "Lập nền Cộng hòa"),
            ("202 TCN", "Scipio thắng Hannibal ở Zama"),
            ("44 TCN", "Caesar bị ám sát"),
            ("27 TCN", "Augustus - hoàng đế đầu tiên"),
            ("117", "Đế quốc đạt lãnh thổ lớn nhất dưới Trajan"),
            ("476", "Tây La Mã sụp đổ"),
        ],
        "places": [("Rome", 41.90, 12.50), ("Carthage", 36.85, 10.32), ("Alesia", 47.54, 4.50),
                   ("Actium", 38.95, 20.75), ("Pompeii", 40.75, 14.49), ("Constantinople", 41.01, 28.98),
                   ("Londinium (London)", 51.51, -0.09), ("Alexandria", 31.20, 29.92)],
        "img": {
            "overview": ["Colosseum Rome", "Roman Forum", "Pantheon Rome"],
            "politics": ["Augustus of Prima Porta", "Roman Senate Cicero Catiline painting", "Julius Caesar bust"],
            "life": ["Roman aqueduct Pont du Gard", "Pompeii street ruins", "Roman baths Bath"],
            "weapons": ["Roman legionary armour", "gladius Roman sword", "Roman ballista reconstruction"],
            "art": ["Roman mosaic", "Pompeii fresco", "Roman portrait bust"],
            "conflicts": ["Battle of Zama painting", "Hannibal crossing the Alps", "Battle of Alesia Vercingetorix"],
            "maps": ["map Roman Empire 117", "map Punic Wars", "map Roman Republic expansion"],
        },
    },
    "🏰 Châu Âu Trung cổ": {
        "period": "khoảng 476 – 1500",
        "summary": (
            "Sau khi Tây La Mã sụp đổ, châu Âu chuyển sang chế độ phong kiến. Giáo hội Công giáo giữ vai trò "
            "trung tâm tinh thần, trong khi các vương quốc, lãnh chúa và hiệp sĩ giành giật quyền lực."
        ),
        "politics": [
            "**Đế quốc Frank / Carolingian** (Charlemagne lên ngôi hoàng đế năm 800).",
            "**Thần thánh La Mã, Pháp, Anh, Tây Ban Nha**: hình thành dần thành các vương quốc.",
            "**Đế quốc Byzantine**: kế tục Đông La Mã, thủ đô Constantinople.",
            "**Giáo hoàng**: đối trọng quyền lực với vua chúa (xung đột phong chức).",
            "**Thế giới Hồi giáo (Abbasid, Seljuk, Ayyubid)**: đối đầu và giao thương với châu Âu.",
        ],
        "countries": ["Pháp", "Anh", "Thần thánh La Mã", "Byzantine", "Tây Ban Nha (Reconquista)", "Abbasid / Ayyubid", "Mông Cổ"],
        "life": (
            "Phần lớn dân là **nông nô** làm ruộng cho lãnh chúa; làng quanh lâu đài và nhà thờ. "
            "Thành thị phát triển từ thế kỷ 11 với phường hội thủ công. Cái chết đen (1347–1351) giết chết "
            "khoảng một phần ba dân châu Âu. Đại học đầu tiên (Bologna, Paris, Oxford) ra đời."
        ),
        "weapons": [
            "**Kiếm dài, giáo kỵ sĩ, rìu chiến, chùy** của kỵ binh hạng nặng.",
            "**Giáp xích, giáp tấm** và mũ sắt; **khiên hình diều**.",
            "**Cung dài Anh (longbow)** – thắng áp đảo ở Crécy và Agincourt.",
            "**Nỏ (crossbow)**, **máy bắn đá trebuchet**, tháp công thành.",
            "**Lâu đài** với tường dày, hào nước và tháp canh là 'vũ khí phòng thủ'.",
        ],
        "art": (
            "Kiến trúc **Romanesque** rồi **Gothic** (nhà thờ lớn Notre-Dame, Chartres); kính màu; "
            "**bản thảo trang trí** của các tu sĩ; thánh ca Gregorian; văn học như *Thần khúc* của Dante."
        ),
        "conflicts": [
            ("Thập tự chinh", "1096–1291", "Các cuộc chiến tranh tôn giáo giành Jerusalem và Thánh địa."),
            ("Cuộc chinh phục Norman", "1066", "William đánh bại Harold ở trận Hastings, chiếm nước Anh."),
            ("Chiến tranh Trăm Năm", "1337–1453", "Anh vs Pháp; Jeanne d'Arc truyền cảm hứng cho Pháp."),
            ("Mông Cổ xâm lược", "thế kỷ 13", "Đế quốc Mông Cổ tràn vào Đông Âu, Trung Đông."),
        ],
        "timeline": [
            ("800", "Charlemagne lên ngôi hoàng đế"),
            ("1066", "Trận Hastings"),
            ("1096", "Thập tự chinh thứ nhất"),
            ("1215", "Magna Carta ở Anh"),
            ("1347", "Cái chết đen đến châu Âu"),
            ("1415", "Trận Agincourt"),
            ("1453", "Constantinople thất thủ"),
        ],
        "places": [("Jerusalem", 31.78, 35.22), ("Hastings", 50.91, 0.49), ("Paris", 48.86, 2.35),
                   ("Constantinople", 41.01, 28.98), ("Acre", 32.93, 35.08), ("Agincourt", 50.46, 2.14),
                   ("Aachen", 50.78, 6.08), ("Orléans", 47.90, 1.91)],
        "img": {
            "overview": ["medieval castle", "Notre-Dame de Paris Gothic", "medieval manuscript illumination"],
            "politics": ["Charlemagne coronation painting", "Magna Carta", "Bayeux Tapestry"],
            "life": ["medieval village life miniature", "medieval peasants harvest", "medieval market scene"],
            "weapons": ["medieval knight armour", "English longbow", "trebuchet medieval"],
            "art": ["Gothic cathedral stained glass", "Book of Kells", "medieval icon painting"],
            "conflicts": ["Battle of Hastings Bayeux", "Siege of Jerusalem 1099 painting", "Battle of Agincourt painting"],
            "maps": ["map Crusades", "map Europe 1000", "map Hundred Years War"],
        },
    },
    "🇻🇳 Đại Việt thời Trần (chống Mông - Nguyên)": {
        "period": "1225 – 1400 (kháng chiến: 1258, 1285, 1288)",
        "summary": (
            "Nhà Trần (1225–1400) xây dựng một nhà nước Đại Việt vững mạnh, 'khoan thư sức dân'. Ba lần đánh bại "
            "đế quốc Mông - Nguyên - đội quân từng chinh phục cả Á - Âu - là trang sử oanh liệt, "
            "với các nhân vật như Trần Thủ Độ, Trần Hưng Đạo, Trần Quang Khải, Phạm Ngũ Lão."
        ),
        "politics": [
            "**Triều Trần**: chế độ quân chủ, lệ 'thái thượng hoàng' truyền ngôi sớm để đảm bảo kế thừa.",
            "**Vương hầu, tôn thất** nắm quân đội; các hội nghị **Bình Than** (1282) và **Diên Hồng** (1284) bàn kế đánh giặc.",
            "**Đế quốc Mông Cổ → nhà Nguyên** (Hốt Tất Liệt): đòi Đại Việt cho mượn đường đánh Chiêm Thành và Nam Tống.",
            "**Chăm-pa**: láng giềng phía nam, vừa giao thương vừa có xung đột.",
            "**Nam Tống**: bị Mông Cổ diệt (1279) – tạo ra bối cảnh nhà Nguyên tập trung xuống phương Nam.",
        ],
        "countries": ["Đại Việt (nhà Trần)", "Đế quốc Mông Cổ / nhà Nguyên", "Chăm-pa", "Nam Tống", "Ai Lao"],
        "life": (
            "Kinh đô **Thăng Long**; nền kinh tế nông nghiệp lúa nước, đê điều được củng cố; thủ công nghiệp "
            "(gốm, dệt) phát triển. Phật giáo (thiền phái Trúc Lâm) thịnh hành, Nho giáo dần có vị thế; "
            "chữ Nôm phát triển. Quân đội theo chế độ **'ngụ binh ư nông'**: lúc bình thường làm ruộng, khi có giặc ra trận."
        ),
        "weapons": [
            "**Gươm, giáo, mác, cung nỏ** – nỏ liên châu và cung tên là chủ lực.",
            "**Voi chiến** và kỵ binh nhỏ; **thuyền chiến** trên sông.",
            "**Cọc gỗ bịt sắt** cắm dưới lòng sông Bạch Đằng lợi dụng thủy triều (1288).",
            "**Chiến thuật 'vườn không nhà trống'**, rút lui chiến lược, đánh du kích rồi phản công.",
            "Quân Nguyên: **kỵ binh cung thủ**, máy bắn đá, hỏa pháo sơ khai.",
        ],
        "art": (
            "Kiến trúc chùa tháp (tháp Phổ Minh), **gốm men ngọc, men nâu** thời Trần, "
            "điêu khắc rồng thời Trần (dáng mảnh, uyển chuyển); văn học yêu nước như "
            "*Hịch tướng sĩ* của Trần Hưng Đạo và thơ của Trần Nhân Tông."
        ),
        "conflicts": [
            ("Kháng chiến chống Mông Cổ lần 1", "1258", "Quân Mông Cổ tiến vào Thăng Long; vua Trần rút lui rồi phản công ở Đông Bộ Đầu."),
            ("Kháng chiến chống Nguyên lần 2", "1285", "Các trận Hàm Tử, Chương Dương, Tây Kết - Thoát Hoan thua chạy."),
            ("Kháng chiến chống Nguyên lần 3", "1287–1288", "Trận Bạch Đằng (4/1288) - Trần Hưng Đạo dùng cọc ngầm tiêu diệt thủy quân Ô Mã Nhi."),
            ("Chiến tranh với Chăm-pa", "cuối thế kỷ 13 – 14", "Hôn nhân Huyền Trân (1306) đổi lấy hai châu Ô, Lý; sau đó xung đột tiếp diễn."),
        ],
        "timeline": [
            ("1225", "Nhà Trần thành lập"),
            ("1258", "Kháng chiến chống Mông Cổ lần 1"),
            ("1284", "Hội nghị Diên Hồng"),
            ("1285", "Chiến thắng Hàm Tử, Chương Dương"),
            ("1288", "Chiến thắng Bạch Đằng"),
            ("1306", "Công chúa Huyền Trân về Chăm-pa"),
            ("1400", "Hồ Quý Ly lập nhà Hồ"),
        ],
        "places": [("Thăng Long (Hà Nội)", 21.03, 105.84), ("Bạch Đằng (khu vực)", 20.93, 106.82),
                   ("Vạn Kiếp (Chí Linh)", 21.10, 106.38), ("Hàm Tử (khu vực Khoái Châu)", 20.85, 105.97),
                   ("Thiên Trường (Nam Định)", 20.43, 106.17), ("Huế (vùng Ô, Lý)", 16.46, 107.59)],
        "img": {
            "overview": ["Trần dynasty Vietnam", "Hanoi Temple of Literature", "Thang Long Imperial Citadel"],
            "politics": ["Trần Hưng Đạo statue", "Trần dynasty emperor", "Kublai Khan portrait"],
            "life": ["Vietnamese rice paddies traditional", "Vietnam ancient pottery Trần dynasty", "Vietnamese village communal house"],
            "weapons": ["Mongol cavalry archer", "Vietnamese ancient crossbow", "Bach Dang stakes"],
            "art": ["Vietnamese dragon sculpture Trần Lý", "Vietnamese pagoda ancient", "Vietnamese ceramics celadon"],
            "conflicts": ["Battle of Bạch Đằng 1288", "Mongol invasions of Vietnam", "Trần Hưng Đạo Bạch Đằng"],
            "maps": ["map Mongol invasions of Vietnam", "map Mongol Empire Kublai", "map Champa Đại Việt"],
        },
    },
    "🪖 Chiến tranh Thế giới thứ nhất": {
        "period": "1914 – 1918",
        "summary": (
            "Vụ ám sát Thái tử Áo-Hung Franz Ferdinand ở Sarajevo (28/6/1914) châm ngòi cho cuộc chiến toàn cầu đầu tiên. "
            "Hệ thống liên minh, chủ nghĩa dân tộc, chạy đua vũ trang và tranh giành thuộc địa kéo cả châu Âu và nhiều "
            "vùng thế giới vào cuộc chiến công nghiệp hóa chưa từng có."
        ),
        "politics": [
            "**Phe Hiệp ước**: Anh, Pháp, Nga (rút lui 1917), sau có Ý, Mỹ (1917), Nhật.",
            "**Phe Liên minh Trung tâm**: Đức, Áo-Hung, Đế quốc Ottoman, Bulgaria.",
            "**Cách mạng Tháng Mười Nga (1917)** đưa Nga ra khỏi chiến tranh (hòa ước Brest-Litovsk).",
            "**Mỹ** tham chiến năm 1917 sau chiến tranh tàu ngầm không hạn chế của Đức.",
            "**Hòa ước Versailles (1919)**: Đức bị phạt nặng; các đế quốc Áo-Hung, Ottoman, Nga, Đức sụp đổ.",
        ],
        "countries": ["Anh", "Pháp", "Nga", "Mỹ", "Đức", "Áo-Hung", "Ottoman", "Ý", "Nhật Bản"],
        "life": (
            "**Chiến hào** trên Mặt trận phía Tây: bùn, chuột, bệnh tật, pháo kích liên miên. "
            "Hậu phương: **phụ nữ thay nam giới** làm trong nhà máy vũ khí, y tá chiến trường; "
            "thực phẩm bị phân phối, tuyên truyền chiến tranh phổ biến. Đại dịch cúm 1918 làm tình hình thêm tồi tệ."
        ),
        "weapons": [
            "**Súng máy Maxim/Vickers** – biến chiến trường thành lò sát sinh.",
            "**Pháo hạng nặng** (Big Bertha), **khí độc** (clo, mù tạt) lần đầu dùng quy mô lớn.",
            "**Xe tăng** (Mark I của Anh, 1916) phá thế bế tắc chiến hào.",
            "**Máy bay** trinh sát rồi tiêm kích (Fokker, Sopwith); **khí cầu Zeppelin**.",
            "**Tàu ngầm U-boat** của Đức và **thiết giáp hạm dreadnought**.",
        ],
        "art": (
            "Nghệ thuật phản ánh nỗi kinh hoàng: **thơ chiến tranh** (Wilfred Owen), **tranh áp phích tuyên truyền**, "
            "hội họa Biểu hiện của Otto Dix, phong trào **Dada** như phản ứng chống chiến tranh; "
            "nhiếp ảnh và phim thời sự lần đầu ghi lại chiến trường."
        ),
        "conflicts": [
            ("Trận Marne", "9/1914", "Pháp-Anh chặn đứng đà tiến của Đức, kết thúc kế hoạch chiến tranh chớp nhoáng."),
            ("Trận Verdun", "2–12/1916", "Gần 700.000 thương vong; biểu tượng sức chịu đựng của Pháp."),
            ("Trận Somme", "7–11/1916", "Xe tăng lần đầu ra trận; hơn một triệu thương vong."),
            ("Chiến dịch Gallipoli", "1915–1916", "Hiệp ước đổ bộ thất bại trước Ottoman."),
            ("Hưu chiến", "11/11/1918", "Đức ký đình chiến ở Compiègne."),
        ],
        "timeline": [
            ("28/6/1914", "Ám sát Franz Ferdinand ở Sarajevo"),
            ("8/1914", "Đức tấn công Bỉ và Pháp"),
            ("1916", "Verdun và Somme"),
            ("4/1917", "Mỹ tuyên chiến với Đức"),
            ("3/1918", "Hòa ước Brest-Litovsk"),
            ("11/11/1918", "Đình chiến"),
            ("28/6/1919", "Hòa ước Versailles"),
        ],
        "places": [("Sarajevo", 43.86, 18.41), ("Verdun", 49.16, 5.38), ("Somme", 50.00, 2.69),
                   ("Ypres", 50.85, 2.88), ("Gallipoli", 40.23, 26.28), ("Versailles", 48.80, 2.12),
                   ("Tannenberg (Stębark)", 53.48, 20.12), ("Compiègne", 49.42, 2.83)],
        "img": {
            "overview": ["World War I trench", "World War I soldiers", "Western Front 1916"],
            "politics": ["Treaty of Versailles signing", "Franz Ferdinand assassination Sarajevo", "Woodrow Wilson Paris Peace Conference"],
            "life": ["women munitions workers World War I", "World War I propaganda poster", "World War I field hospital"],
            "weapons": ["Mark I tank 1916", "Maxim machine gun", "Sopwith Camel", "German U-boat World War I"],
            "art": ["Otto Dix war painting", "World War I poster art", "John Singer Sargent Gassed"],
            "conflicts": ["Battle of Verdun", "Battle of the Somme", "Gallipoli campaign ANZAC"],
            "maps": ["map World War I alliances", "map Western Front 1914-1918", "map Europe after Treaty of Versailles"],
        },
    },
    "💣 Chiến tranh Thế giới thứ hai": {
        "period": "1939 – 1945",
        "summary": (
            "Cuộc chiến tranh lớn nhất và đẫm máu nhất lịch sử loài người, với 70–85 triệu người chết. "
            "Sự trỗi dậy của chủ nghĩa phát xít, chính sách nhượng bộ, và khủng hoảng kinh tế tạo bối cảnh cho cuộc xung đột "
            "kéo dài từ châu Âu sang châu Á - Thái Bình Dương."
        ),
        "politics": [
            "**Phe Trục**: Đức Quốc xã (Hitler), Ý (Mussolini), Nhật Bản (Thiên hoàng Hirohito).",
            "**Đồng minh**: Anh (Churchill), Liên Xô (Stalin), Mỹ (Roosevelt, Truman), Trung Hoa, Pháp Tự do.",
            "**Hiệp ước Molotov-Ribbentrop (1939)** chia Đông Âu giữa Đức và Liên Xô, trước khi Đức tấn công Liên Xô (1941).",
            "**Đại Tây Dương Hiến chương, Hội nghị Yalta, Potsdam** vạch hình thế giới hậu chiến.",
            "**Holocaust**: Đức Quốc xã diệt chủng khoảng 6 triệu người Do Thái cùng nhiều nhóm khác.",
        ],
        "countries": ["Đức", "Ý", "Nhật Bản", "Anh", "Liên Xô", "Mỹ", "Trung Hoa", "Pháp", "Ba Lan"],
        "life": (
            "**Phân phối lương thực bằng tem phiếu**, không kích dội xuống thành phố (Blitz, Dresden, Tokyo); "
            "hàng triệu người sơ tán, tị nạn. Phụ nữ vào nhà máy ('Rosie the Riveter'). "
            "Dưới chế độ chiếm đóng, nhiều nơi có phong trào kháng chiến; trại tập trung và lao động cưỡng bức."
        ),
        "weapons": [
            "**Xe tăng**: Panzer, T-34 (Liên Xô), Sherman (Mỹ), Tiger.",
            "**Máy bay**: Spitfire, Messerschmitt Bf 109, B-17, Zero; **tàu sân bay** thay thế thiết giáp hạm.",
            "**Radar, Enigma và giải mã**, **tên lửa V-2**.",
            "**Tàu ngầm U-boat** và **đoàn hộ tống** trong Trận Đại Tây Dương.",
            "**Bom nguyên tử** (Hiroshima 6/8/1945, Nagasaki 9/8/1945).",
        ],
        "art": (
            "**Áp phích tuyên truyền** hai phe, phim ảnh và phóng sự chiến tranh, "
            "hội họa phản chiến, nhạc swing và nhạc thời chiến, văn học chứng nhân (Anne Frank, Primo Levi). "
            "Nhiều tác phẩm nghệ thuật bị Quốc xã cướp đoạt và sau này được truy tìm."
        ),
        "conflicts": [
            ("Đức xâm lược Ba Lan", "1/9/1939", "Điểm khởi đầu chính thức của chiến tranh ở châu Âu."),
            ("Trận chiến nước Anh", "1940", "Không quân Anh (RAF) ngăn Luftwaffe, Đức hoãn kế hoạch đổ bộ."),
            ("Stalingrad", "8/1942–2/1943", "Bước ngoặt ở mặt trận phía Đông."),
            ("Trân Châu Cảng", "7/12/1941", "Nhật tấn công, Mỹ chính thức tham chiến."),
            ("Midway và Normandy", "6/1942 và 6/1944", "Hải chiến Thái Bình Dương; đổ bộ D-Day mở mặt trận phía Tây."),
            ("Kết thúc", "5/1945 và 8/1945", "Đức đầu hàng 8/5; Nhật đầu hàng 15/8 (ký 2/9/1945)."),
        ],
        "timeline": [
            ("1/9/1939", "Đức tấn công Ba Lan"),
            ("6/1940", "Pháp thất thủ"),
            ("22/6/1941", "Chiến dịch Barbarossa"),
            ("7/12/1941", "Trân Châu Cảng"),
            ("2/1943", "Stalingrad kết thúc"),
            ("6/6/1944", "D-Day"),
            ("8/5/1945", "Chiến thắng ở châu Âu"),
            ("2/9/1945", "Nhật ký đầu hàng"),
        ],
        "places": [("Warsaw", 52.23, 21.01), ("Dunkirk", 51.03, 2.38), ("Stalingrad (Volgograd)", 48.71, 44.51),
                   ("Pearl Harbor", 21.36, -157.97), ("Normandy (Omaha Beach)", 49.37, -0.87),
                   ("Berlin", 52.52, 13.40), ("Hiroshima", 34.39, 132.45), ("El Alamein", 30.83, 28.95),
                   ("Midway Atoll", 28.21, -177.38)],
        "img": {
            "overview": ["World War II", "World War II soldiers", "Second World War photograph"],
            "politics": ["Yalta Conference Churchill Roosevelt Stalin", "Adolf Hitler rally Nuremberg", "Potsdam Conference"],
            "life": ["Blitz London civilians", "Rosie the Riveter poster", "World War II ration"],
            "weapons": ["T-34 tank", "Spitfire fighter", "B-17 Flying Fortress", "Enigma machine"],
            "art": ["World War II propaganda poster", "World War II war art painting", "Anne Frank"],
            "conflicts": ["Battle of Stalingrad", "D-Day Normandy landings", "attack on Pearl Harbor", "Battle of Midway"],
            "maps": ["map World War II Europe 1942", "map Pacific War", "map World War II alliances"],
        },
    },
}

TABS = ["📖 Tổng quan", "🏛️ Chính trị & các nước", "🏘️ Đời sống", "⚔️ Vũ khí & quân sự",
        "🎨 Nghệ thuật", "🔥 Xung đột & chiến tranh", "🗺️ Bản đồ", "🔎 Tìm ảnh tự do"]

# ------------------------------------------------------------------
# 3. GIAO DIỆN
# ------------------------------------------------------------------
st.markdown(
    """
    <style>
    .main-title {font-size:2.6rem; font-weight:800; margin-bottom:0;}
    .sub-title {color:#8a8a8a; margin-top:0;}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("🏛️ Dòng chảy Lịch sử")
    era_name = st.radio("Chọn thời kỳ", list(ERAS.keys()))
    per_query = st.slider("Số ảnh mỗi từ khóa", 1, 6, 3,
                          help="Càng cao càng nhiều ảnh nhưng tải lâu hơn.")
    cols_n = st.select_slider("Số cột ảnh", options=[2, 3, 4], value=3)
    st.caption("Ảnh lấy từ Wikimedia Commons. Bấm 'Nguồn / giấy phép' dưới mỗi ảnh để xem tác giả.")

era = ERAS[era_name]

st.markdown(f"<p class='main-title'>{era_name}</p>", unsafe_allow_html=True)
st.markdown(f"<p class='sub-title'>⏳ {era['period']}</p>", unsafe_allow_html=True)

tabs = st.tabs(TABS)
img = era["img"]

# --- Tổng quan ---
with tabs[0]:
    st.subheader("Tổng quan")
    st.write(era["summary"])
    st.subheader("🕰️ Dòng thời gian")
    tl = pd.DataFrame(era["timeline"], columns=["Mốc", "Sự kiện"])
    st.table(tl.set_index("Mốc"))
    st.subheader("📸 Hình ảnh minh họa")
    show_gallery(img["overview"], per_query, cols_n)

# --- Chính trị & các nước ---
with tabs[1]:
    st.subheader("Tình hình chính trị")
    for p in era["politics"]:
        st.markdown(f"- {p}")
    st.subheader("Các quốc gia / thế lực chính")
    st.write(" • ".join(f"**{c}**" for c in era["countries"]))
    st.subheader("📸 Hình ảnh")
    show_gallery(img["politics"], per_query, cols_n)

# --- Đời sống ---
with tabs[2]:
    st.subheader("Đời sống xã hội")
    st.write(era["life"])
    st.subheader("📸 Hình ảnh")
    show_gallery(img["life"], per_query, cols_n)

# --- Vũ khí ---
with tabs[3]:
    st.subheader("Vũ khí & quân sự")
    for w in era["weapons"]:
        st.markdown(f"- {w}")
    st.subheader("📸 Hình ảnh")
    show_gallery(img["weapons"], per_query, cols_n)

# --- Nghệ thuật ---
with tabs[4]:
    st.subheader("Nghệ thuật & văn hóa")
    st.write(era["art"])
    st.subheader("📸 Hình ảnh")
    show_gallery(img["art"], per_query, cols_n)

# --- Xung đột ---
with tabs[5]:
    st.subheader("Các cuộc xung đột & chiến tranh")
    for name, when, desc in era["conflicts"]:
        with st.expander(f"⚔️ {name}  ({when})", expanded=False):
            st.write(desc)
    st.subheader("📸 Hình ảnh")
    show_gallery(img["conflicts"], per_query, cols_n)

# --- Bản đồ ---
with tabs[6]:
    st.subheader("Bản đồ các địa điểm quan trọng")
    df = pd.DataFrame(era["places"], columns=["Địa điểm", "lat", "lon"])
    st.map(df, latitude="lat", longitude="lon", size=40000, zoom=None)
    st.dataframe(df.rename(columns={"lat": "Vĩ độ", "lon": "Kinh độ"}), use_container_width=True)
    st.caption("Tọa độ mang tính tham khảo (vị trí hiện đại gần đúng của địa danh lịch sử).")
    st.subheader("🗺️ Bản đồ lịch sử")
    show_gallery(img["maps"], per_query + 1, cols_n)

# --- Tìm ảnh tự do ---
with tabs[7]:
    st.subheader("Tìm ảnh lịch sử theo từ khóa bất kỳ")
    kw = st.text_input("Nhập từ khóa (nên dùng tiếng Anh cho nhiều kết quả):",
                       value=era_name.split(" ", 1)[1])
    n = st.slider("Số ảnh", 3, 24, 9)
    if kw:
        show_gallery([kw], n, cols_n)

st.divider()
st.caption("Ứng dụng giáo dục - nội dung tóm lược, hãy tham khảo thêm sách giáo khoa và tài liệu học thuật để nghiên cứu sâu.")
