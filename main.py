import os
import random 
from kivy.app import App
from kivy.core.window import Window 
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button 
from kivy.uix.label import Label 
from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse

# base wholesale price per metre (Rs)
FABRICS = {"Cotton": 40, "Linen": 70, "Denim": 90, "Wool": 130,
           "Velvet": 180, "Silk": 250}
DAYS, GOAL, START_CASH, RENT = 30, 20000, 2000, 100

Window.clearcolor = (0.05, 0.05, 0.07, 1)

# Put NotoSansGurmukhi-Regular.ttf next to main.py for Punjabi text;
# without it the shopkeeper speaks in Roman Punjabi (no empty boxes).
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NotoSansGurmukhi-Regular.ttf")
HAS = os.path.exists(FONT)
LINES = { # key: (Gurmukhi, Roman)
    "hi": ("ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ ਜੀ!", "Sat Sri Akal ji!"),
    "sold": ("ਧੰਨਵਾਦ ਜੀ, ਫੇਰ ਆਇਓ!", "Dhanwaad ji, fer aayio!"),
    "deal": ("ਚੱਲੋ ਜੀ, ਤੁਹਾਡੇ ਲਈ ਠੀਕ ਏ!", "Chalo ji, tuhade layi theek ae!"),
    "walk": ("ਲੈ ਜੀ, ਗਾਹਕ ਤੁਰ ਗਿਆ।", "Lai ji, gahak tur gaya."),
    "ok": ("ਕੋਈ ਗੱਲ ਨਹੀਂ ਜੀ।", "Koi gal nahi ji."),
    "nostock": ("ਜੀ, ਇਹ ਕੱਪੜਾ ਮੁੱਕ ਗਿਆ।", "Ji, eh kapda mukk gaya."),
    "day": ("ਨਵਾਂ ਦਿਨ, ਨਵੀਂ ਕਮਾਈ!", "Navan din, navi kamai!"), 
}


class Lady(Widget):
    """Punjabi shopkeeper drawn with plain shapes (no image file needed)."""
    
    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(pos=self.redraw, size=self.redraw)
        
    def redraw(self, *a):
        self.canvas.clear()
        r, cx, y = min(self.width, self.height) / 2, self.center_x, self.y
        parts = [((.8, .2, .4), -.9, 0, 1.8, 1.1),     # suit
                 ((.95, .75, .2), -.9, 0, .9, 1.1),    # dupatta
                 ((.12, .06, .04), -.5, .75, 1, 1.1),  # hair
                 ((.9, .7, .55), -.4, .8, .8, .95),    # face
                 ((.1, .05, .05), -.22, 1.3, .1, .1),  # eyes
                 ((.1, .05, .05), .12, 1.3, .1, .1),
                 ((.9, .1, .1), -.05, 1.5, .1, .1)]    # bindi
        with self.canvas:
            for c, dx, dy, w, h in parts:
                Color(*c)
                Ellipse(pos=(cx + dx * r, y + dy * r), size=(w * r, h * r))
         
                
def btn(text, cb, **kw):
    b = Button(text=text, font_size="18sp", background_normal="",
               background_color=kw.pop("color", (0.2, 0.25, 0.35, 1)), **kw)
    b.bind(on_release=lambda *a: cb())
    return b
    
    
def lbl(text="", size=18, **kw):
    l = Label(text=text, font_size=f"{size}sp", halign="center",
                 valign="middle", **kw)
    l.bind(size=lambda w, s: setattr(w, "text_size", s))
    return l
                 
                 
class Game(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=8, spacing=6, **kw)
        self.hud = lbl(size=20, size_hint_y=.08)
        self.note = lbl(size=16, size_hint_y=.08, color=(1, .85, .4, 1))
        self.body = BoxLayout(orientation="vertical", spacing=6)
        bar = BoxLayout(size_hint_y=.1, spacing=6)
        bar.add_widget(btn("Market", lambda: self.show("market")))
        bar.add_widget(btn("Shop", lambda: self.show("shop")))
        bar.add_widget(btn("End Day", self.next_day, color=(.6, .3, .2, 1)))
        for w in (self.hud, self.note, self.body, bar):
            self.add_widget(w)
        self.bar = bar
        self.reset()
        
    # ----------- game state --------------
    def reset(self):
        self.cash, self.day, self.over = START_CASH, 1, False
        self.stock = {f: 0 for f in FABRICS}
        self.msg = "Buy fabric cheap, sell it dear!"
        self.said = "hi"
        self.view = "market"
        self.new_day()
        
    def new_day(self):
        # today's wholesale price swings; customers pay near retail
        self.wp = {f: max(5, int(b * random.uniform(.7, 1.3)))
                   for f, b in FABRICS.items()}
        self.cust = []
        for _ in range(random.randint(3, 6)):
            f = random.choice(list(FABRICS))
            self.cust.append({"f": f, "m": random.randint(1, 6),
                              "p": int(FABRICS[f] * random.uniform(1.0, 1.7))})
        self.draw()
            
    def show(self, v):
        self.view = v
        self.draw()
        
    def say(self, m, key=None):
        self.msg = m
        self.said = key or self.said
        self.draw()
        
    # ----------- actions ------------
    def buy(self, f, n):
        cost = self.wp[f] * n
        if self.cash < cost:
            return self.say("Not enough cash!", "ok")
        self.cash -= cost
        self.stock[f] += n
        self.say(f"Bought {n}m {f} for Rs {cost}")
        
    def sell(self, price=None, key="sold"):
        c = self.cust[0]
        price = price or c["p"]
        if self.stock[c["f"]] < c["m"]:
            return self.say(f"You need {c['m']}m {c['f']} in stock!", "nostock")
        self.stock[c["f"]] -= c["m"]
        gain = price * c["m"]
        self.cash += gain
        self.cust.pop(0)
        self.say(f"Sold! +Rs {gain}", key)
        
    def haggle(self):
        c = self.cust[0]
        if random.random() < .5:
            self.sell(int(c["p"] * 1.2), "deal")
        else:
            self.cust.pop(0)
            self.say("Customer walked away angry!", "walk")
            
    def refuse(self):
        self.cust.pop(0)
        self.say("Customer sent away.", "ok")
        
    def next_day(self):
        if self.over:
            return 
        self.cash -= RENT
        self.day += 1
        if self.cash < 0 or self.day > DAYS:
            self.over = True
            return self.draw()
        self.msg = f"New day! Shop rent Rs {RENT} paid."
        self.said = "day"
        self.new_day()
        
    # ----------- drawing -----------
    def draw(self):
        self.hud.text = f"Day {min(self.day, DAYS)}/{DAYS}   CASH: Rs {self.cash}   Goal: Rs {GOAL}"
        self.note.text = self.msg
        self.body.clear_widgets()
        self.bar.disabled = self.over 
        if self.over:
            return self.draw_over()
        if self.view == "market":
            self.body.add_widget(lbl("WHOLESALE MARKET (today's prices)", 16,
                                     size_hint_y=.1))
            for f in FABRICS:
                row = BoxLayout(spacing=6)
                row.add_widget(lbl(f"{f}\nRs {self.wp[f]}/m  |  have {self.stock[f]}m",
                                   16, size_hint_x=.5))
                row.add_widget(btn("+1m", lambda f=f: self.buy(f, 1)))
                row.add_widget(btn("+5m", lambda f=f: self.buy(f, 5)))
                self.body.add_widget(row)
        else:
            talk = BoxLayout(size_hint_y=.22, spacing=6)
            talk.add_widget(Lady(size_hint_x=.3))
            talk.add_widget(lbl(LINES[self.said][0 if HAS else 1], 20,
                                font_name=FONT if HAS else "Roboto",
                                color=(.9, .75, .9, 1)))
            self.body.add_widget(talk)
            have = "  ".join(f"{f[:3]}:{m}" for f, m in self.stock.items())
            self.body.add_widget(lbl(f"Stock (m)  {have}", 15, size_hint_y=.12))
            if not self.cust:
                self.body.add_widget(lbl("No more customers today.\nPress End Day.", 20))
                return 
            c = self.cust[0]
            self.body.add_widget(lbl(
                f"Customer ({len(self.cust)} waiting)\nwants {c['m']}m {c['f']}\n"
                f"offers Rs {c['p']}/m = Rs {c['p'] * c['m']}", 20))
            row = BoxLayout(size_hint_y=.25, spacing=6)
            row.add_widget(btn("Sell", self.sell, color=(.2, .5, .3, 1)))
            row.add_widget(btn("Haggle +20%", self.haggle))
            row.add_widget(btn("Refuse", self.refuse, color=(.5, .2, .2, 1)))
            self.body.add_widget(row)
            
    def draw_over(self):
        won = self.cash >= GOAL
        txt = ("YOU WIN! Great trader!" if won else
               "Game over." if self.cash < 0 else "Time's up - goal missed.")
        self.body.add_widget(lbl(f"{txt}\nFinal cash: Rs {self.cash}", 24))
        self.body.add_widget(btn("Play Again", self.reset, size_hint_y=.2))
        self.bar.disabled = True
        
        
class FabricApp(App):
    def build(self):
        return Game()
        
        
if __name__ == "__main__":
    FabricApp().run()
    
            
        
