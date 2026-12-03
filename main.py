from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.popup import Popup
from kivy.core.text import LabelBase
import base64, binascii, zlib, os

class TUY6App(App):
    def build(self):
        self.title = "TUY6+"
        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        root.add_widget(Label(text="[b]TUY6+[/b]  |  استعادة ملفاتك", markup=True, size_hint_y=None, height=42))
        self.status = Label(text="اختر ملفًا تملكه لتحليله أو استعادة ترميز معروف.", size_hint_y=None, height=52)
        root.add_widget(self.status)
        self.path = TextInput(hint_text="مسار الملف المختار", readonly=True, size_hint_y=None, height=44)
        root.add_widget(self.path)
        root.add_widget(Button(text="اختيار ملف", size_hint_y=None, height=48, on_release=self.choose_file))
        self.password = TextInput(password=True, hint_text="كلمة المرور (اختياري)", size_hint_y=None, height=44)
        root.add_widget(self.password)
        root.add_widget(Label(text="نوع الاستعادة:", size_hint_y=None, height=28))
        row = BoxLayout(size_hint_y=None, height=48, spacing=6)
        for label, mode in [("Base64","b64"),("Hex","hex"),("Zlib","zlib")]:
            row.add_widget(Button(text=label, on_release=lambda btn, m=mode: self.process(m)))
        root.add_widget(row)
        self.progress = ProgressBar(max=100, value=0, size_hint_y=None, height=18)
        root.add_widget(self.progress)
        root.add_widget(Button(text="حفظ الناتج كنسخة جديدة", size_hint_y=None, height=48, on_release=self.save_output))
        self.note = Label(text="الملف الأصلي لا يتم تعديله. لا يمكن فك تشفير حقيقي دون المفتاح الصحيح.", size_hint_y=None, height=55)
        root.add_widget(self.note)
        self.data = None
        self.output = None
        return root

    def choose_file(self, *_):
        chooser = FileChooserListView(path="/storage/emulated/0", filters=["*.py","*.txt","*.bin","*.dat","*.enc","*"])
        box = BoxLayout(orientation="vertical", spacing=6)
        box.add_widget(chooser)
        buttons = BoxLayout(size_hint_y=None, height=48)
        pop = Popup(title="اختر الملف", content=box, size_hint=(.95,.9))
        def select(*_):
            if chooser.selection:
                self.path.text = chooser.selection[0]
                self.data = None
                self.output = None
                self.status.text = "تم اختيار الملف."
                pop.dismiss()
        buttons.add_widget(Button(text="تحديد", on_release=select))
        buttons.add_widget(Button(text="إلغاء", on_release=pop.dismiss))
        box.add_widget(buttons)
        pop.open()

    def process(self, mode):
        if not self.path.text or not os.path.isfile(self.path.text):
            self.status.text = "اختر ملفًا أولًا."
            return
        try:
            with open(self.path.text, "rb") as f:
                raw = f.read()
            self.progress.value = 25
            if mode == "b64":
                result = base64.b64decode(raw, validate=True)
            elif mode == "hex":
                result = binascii.unhexlify(b"".join(raw.split()))
            else:
                result = zlib.decompress(raw)
            self.progress.value = 100
            self.output = result
            self.status.text = f"نجحت العملية: {len(result)} بايت. احفظ الناتج كنسخة جديدة."
        except Exception as e:
            self.output = None
            self.progress.value = 0
            self.status.text = "تعذر فك هذا الترميز؛ قد لا يكون الملف بهذا النوع أو قد يكون تالفًا."

    def save_output(self, *_):
        if self.output is None:
            self.status.text = "نفّذ عملية استعادة ناجحة أولًا."
            return
        chooser = FileChooserListView(path="/storage/emulated/0", dirselect=True)
        box = BoxLayout(orientation="vertical", spacing=6)
        name = TextInput(text="TUY6_output.bin", size_hint_y=None, height=44)
        box.add_widget(chooser); box.add_widget(name)
        buttons = BoxLayout(size_hint_y=None, height=48)
        pop = Popup(title="اختر مجلد الحفظ واسم الملف", content=box, size_hint=(.95,.9))
        def save(*_):
            folder = chooser.path
            filename = os.path.basename(name.text.strip()) or "TUY6_output.bin"
            try:
                os.makedirs(folder, exist_ok=True)
                dest = os.path.join(folder, filename)
                with open(dest, "wb") as f: f.write(self.output)
                self.status.text = "تم حفظ النسخة الجديدة."
                pop.dismiss()
            except Exception:
                self.status.text = "تعذر الحفظ. تحقق من صلاحيات الملفات."
        buttons.add_widget(Button(text="حفظ", on_release=save))
        buttons.add_widget(Button(text="إلغاء", on_release=pop.dismiss))
        box.add_widget(buttons); pop.open()

if __name__ == "__main__":
    TUY6App().run()
