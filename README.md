# Limakruk Bot

โปรแกรมให้เอนจินหมากรุกไทยเล่นบน [limakruk.org](https://limakruk.org) ด้วยบัญชีบอต รับคำท้าจากผู้เล่นและจากบอตตัวอื่นได้

เล่นได้หกแบบ คือ หมากรุกไทย หมากป้อง Ouk Chaktrang หมากรุกอาเซียน หมากวอก และ Makruk 960

บอตทำงานบนเครื่องของคุณ ต้องเปิดเครื่องและโปรแกรมไว้ บอตจึงจะออนไลน์

## เริ่มใช้งาน

### 1. ติดตั้ง

ต้องมี Python 3.11 ขึ้นไป และ [Git](https://git-scm.com/downloads) เปิดเทอร์มินัลแล้วดาวน์โหลดโปรแกรม

```bash
git clone https://github.com/vantroot/limakruk-bot.git
cd limakruk-bot
```

ไม่มี Git ก็ได้ กด **Code → Download ZIP** ใน[หน้าโครงการ](https://github.com/vantroot/limakruk-bot) แตกไฟล์ แล้วเปิดเทอร์มินัลในโฟลเดอร์นั้น

ติดตั้งส่วนประกอบ

macOS และ Linux:

```bash
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp config.yml.default config.yml
```

Windows:

```bat
py -m venv venv
venv\Scripts\pip install -r requirements.txt
copy config.yml.default config.yml
```

### 2. ใส่เอนจิน

ใช้ [Fairy-Stockfish](https://github.com/fairy-stockfish/Fairy-Stockfish/releases) เท่านั้น Stockfish ปกติเล่นหมากรุกไทยไม่ได้

- **macOS:** รัน `brew install fairy-stockfish` แล้วตั้ง `engine.dir` ใน `config.yml` เป็นโฟลเดอร์ที่ได้จาก `dirname "$(which fairy-stockfish)"`
- **Linux:** ดาวน์โหลด `fairy-stockfish-largeboard_x86-64` วางใน `engines/` เปลี่ยนชื่อเป็น `fairy-stockfish` แล้วรัน `chmod +x engines/fairy-stockfish`
- **Windows:** ดาวน์โหลด `fairy-stockfish-largeboard_x86-64.exe` วางใน `engines\` แล้วตั้ง `engine.name` ใน `config.yml` เป็นชื่อไฟล์นี้

### 3. เตรียมบัญชีบอต

1. [สมัครบัญชีใหม่](https://limakruk.org/signup)สำหรับบอต **ห้ามเล่นเกมในบัญชีนี้ก่อน** เพราะจะเปลี่ยนเป็นบอตไม่ได้
2. ล็อกอินบัญชีนั้น แล้ว[สร้าง token](https://limakruk.org/account/oauth/token/create?scopes[]=bot:play&description=Limakruk+Bot) ที่มีสิทธิ์ `bot:play`
3. ใส่ token ในบรรทัด `token` ของ `config.yml`

token ใช้แทนรหัสผ่านได้ อย่าส่งให้ใครและอย่าอัปโหลด `config.yml` ถ้าหลุด ให้ลบ token ในหน้าบัญชีแล้วสร้างใหม่

4. เขียนประวัติสั้น ๆ ใน[โปรไฟล์](https://limakruk.org/account/profile) บอตที่ไม่มีประวัติจะไม่ขึ้นในรายชื่อบอตออนไลน์

### 4. เปิดบอต

ครั้งแรกใส่ `-u` เพื่อเปลี่ยนเป็นบัญชีบอต **เปลี่ยนกลับไม่ได้** และบัญชีจะเล่นได้ผ่านโปรแกรมเท่านั้น อย่าทำกับบัญชีที่คุณใช้เล่นหรือใช้ดูแลเว็บ

```bash
venv/bin/python limakruk-bot.py -u
```

ครั้งต่อไป:

```bash
venv/bin/python limakruk-bot.py
```

บน Windows ใช้ `venv\Scripts\python` แทน `venv/bin/python`

เมื่อขึ้นว่า `awaiting challenges` บอตจะอยู่ใน[รายชื่อบอตออนไลน์](https://limakruk.org/player/bots) ใครก็ท้าเล่นได้ กด Ctrl+C เพื่อปิด และอย่าเปิดโปรแกรมสองชุดด้วย token เดียวกัน

## ตั้งค่า

แก้ใน `config.yml` ซึ่งมีคำอธิบายทุกบรรทัด ที่ใช้บ่อยคือ

| ค่า | ใช้ทำอะไร |
| --- | --- |
| `challenge.variants` | แบบที่รับเล่น |
| `challenge.concurrency` | เล่นพร้อมกันได้กี่เกม |
| `challenge.time_controls`, `modes` | เวลาที่รับ และเกมคิดเรตติ้งหรือไม่ |
| `engine.uci_options.Threads`, `Hash` | จำนวนซีพียูและแรม (MB) ต่อหนึ่งเกม |
| `engine.uci_options.Skill Level` | ความเก่ง ตั้งแต่ -20 ถึง 20 เพิ่มบรรทัดนี้เองถ้าอยากให้อ่อนลง |
| `engine.draw_or_resign` | ขอเสมอและยอมแพ้เมื่อไร |
| `matchmaking.allow_matchmaking` | ให้บอตไปท้าบอตตัวอื่นเอง |

ใส่ token ในตัวแปร `LICHESS_BOT_TOKEN` แทนใน `config.yml` ก็ได้

เขียนเอนจินเองด้วย Python ได้ใน `homemade.py` ดูตัวอย่าง `RandomMove` แล้วตั้ง `protocol: "homemade"` และ `name: "RandomMove"`

## สำหรับผู้พัฒนา

กติกาและการแปลงชื่อหมากให้เอนจินอยู่ใน `lib/makruk.py` เว็บเรียกเม็ดว่า `q` และโคนว่า `b` ทุกแบบ ส่วน Fairy-Stockfish ใช้ตัวอักษรของแต่ละแบบ

```bash
venv/bin/pip install -r test_bot/test-requirements.txt
venv/bin/python -m pytest
venv/bin/ruff check --config test_bot/ruff.toml
venv/bin/mypy --strict .
```

## ที่มาและสัญญาอนุญาต

ดัดแปลงจาก [lichess-bot](https://github.com/lichess-bot-devs/lichess-bot) รุ่น 2026.12.27.2 โดยเปลี่ยนกติกาเป็นหมากรุกไทย และตัดหมากรุกสากล เอนจิน XBoard ตำราเปิดหมาก และฐานข้อมูลตาจบออก ผู้พัฒนา lichess-bot ไม่ได้ดูแลหรือรับรองโปรแกรมนี้

ใช้ [python-chess](https://github.com/niklasf/python-chess) คุยกับเอนจิน และ pyffish ของ [Fairy-Stockfish](https://github.com/fairy-stockfish/Fairy-Stockfish) สำหรับกติกา

เผยแพร่ภายใต้สัญญาอนุญาต AGPL-3.0 ดู [LICENSE](LICENSE)
