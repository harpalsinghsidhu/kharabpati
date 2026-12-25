from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label 
from kivy.uix.popup import Popup 
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.utils import get_color_from_hex as hx

START = 10**12
# name, price, people helped, income every 5 s, picture file in img/
ITEMS = [
 ("Samosa", 1, 0, 0, "samosa"),
 ("Smartphone", 800, 0, 0, "phone"),
 ("Tractor", 10000, 0, 0, "tractor"),
 ("Sports car", 300000, 0, 0, "car"),
 ("Langar for a year", 1000000, 5000, 0, "langar"),
 ("School", 5000000, 1000, 0, "school"),
 ("Mansion", 20000000, 0, 0, "mansion"),
 ("Private jet", 70000000, 0, 0, "jet"),
 ("Hospital", 500000000, 100000, 0, "hospital"),
 ("Cricket team", 1000000000, 0, 500000, "cricket"),
 ("Space mission", 10000000000, 0, 0, "space"),
 ("Smart city", 100000000000, 2000000, 50000000, "city"),
]

def text(t, size=15, **kw):
    lb = Label(text=t, font_size=sp(size), halign="center", valign="middle", **kw)
    lb.bind(size=lambda w, v: setattr(w, "text_size", v))
    return lb
    
def button(t, color, action, **kw):
    b = Button(text=t, background_normal="", background_color=hx(color), font_size=sp(15), **kw)
    b.bind(on_release=lambda *_: action())
    return b
    
class Kharabpati(App):
    def build(self):
        self.store = JsonStore(self.user_data_dir + "/save.json")
        data = self.store.get("game") if self.store.exists("game") else {}
        self.money = data.get("money", START)
        self.owned = data.get("owned", [0]*len(ITEMS))
        self.done = data.get("done", False)
        self.qty = 1
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        root.add_widget(text("Kharabpati: spend it all", 20, size_hint_y=None, height=dp(34), color=hx("ffc940")))
        self.balance = text("", 30, size_hint_y=None, height=dp(48), bold=True)
        self.bar = ProgressBar(max=100, size_hint_y=None, height=dp(12))
        root.add_widget(self.balance)
        root.add_widget(self.bar)
        top = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        self.qty_btn = button("Buy: x1", "3050a0", self.next_qty)
        top.add_widget(self.qty_btn)
        top.add_widget(button("Receipt", "207060", self.receipt))
        top.add_widget(button("Restart", "803040", self.confirm))
        root.add_widget(top)
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        box.bind(minimum_height=box.setter("height"))
        self.counts = []
        for i, (name, price, _, _, pic) in enumerate(ITEMS):
            row = BoxLayout(size_hint_y=None, height=dp(100), spacing=dp(6))
            row.add_widget(Image(source=f"img/{pic}.png", size_hint_x=.28))
            info = text("")
            self.counts.append(info)
            row.add_widget(info)
            side = BoxLayout(orientation="vertical", size_hint_x=.25, spacing=dp(4))
            side.add_widget(button("Buy", "2e8b40", lambda i=i: self.trade(i, 1)))
            side.add_widget(button("Sell", "555560", lambda i=i: self.trade(i, -1)))
            row.add_widget(side)
            box.add_widget(row)
        scroll = ScrollView()
        scroll.add_widget(box)
        root.add_widget(scroll)
        Clock.schedule_interval(self.earn, 5)
        self.refresh()
        return root
        
    def next_qty(self):
        self.qty = {1: 10, 10: 100, 100: 1000, 1000: 1}[self.qty]
        self.qty_btn.text = f"Buy: x{self.qty}"
        
    def trade(self, i, sign):
        price = ITEMS[i][1]
        limit = self.money // price if sign > 0 else self.owned[i]
        n = min(self.qty, limit)
        self.owned[i] += sign * n
        self.money -= sign * n * price
        self.refresh()
        
    def earn(self, dt):
        gain = sum(n * item[3] for n, item in zip(self.owned, ITEMS))
        if gain and not self.done:
            self.money += gain
            self.refresh()
            
    def refresh(self):
        self.balance.text = f"${self.money:,}"
        self.bar.value = max(0, min(100, 100 * (START - self.money) / START))
        for lb, n, (name, price, _, income, _) in zip(self.counts, self.owned, ITEMS):
            extra = f"\nEarns ${income:,}" if income else ""
            lb.text = f"{name}\n${price:,}\nOwned: {n:,}{extra}"
        won = self.money < 1000000 and not self.done
        if won:
            self.done = True
        self.store.put("game", money=self.money, owned=self.owned, done=self.done)
        if won:
            self.receipt()
            
    def receipt(self):
        rows = list(zip(self.owned, ITEMS))
        spent = sum(n * it[1] for n, it in rows)
        good = sum(n * it[1] for n, it in rows if it[2])
        helped = sum(n * it[2] for n, it in rows)
        title = "Daani Sardar" if spent and good / spent > .5 else "Shaukeen Kharabpati"
        lines = [f"{it[0]} x {n:,} = ${n*it[1]:,}" for n, it in rows if n]
        lines.append(f"\nPeople helped (game estimate): {helped:,}\nYour title: {title}")
        Popup(title="You spent it!" if self.done else "Your receipt",
              content=text("\n".join(lines), 14), size_hint=(.95, .75)).open()
              
    def confirm(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8))
        pop = Popup(title="Start again?", content=box, size_hint=(.8, .35))
        def reset():
            self.money, self.owned, self.done = START, [0]*len(ITEMS), False
            self.refresh()
            pop.dismiss()
        box.add_widget(button("Yes, restart", "803040", reset))
        box.add_widget(button("Keep playing", "3050a0", pop.dismiss))
        pop.open()
        
Kharabpati().run()
