#!/usr/bin/env python3
import gi
import sys

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

# Ajustamos o import á túa estrutura de cartafoles
# Supoñendo que dentro de 'BD/conexion.py' a clase se chama 'ConexionBD'
from BD.conexion import ConexionBD


class FormularioMascota(Gtk.Dialog):
    """Diálogo para engadir mascotas con controis variados."""

    def __init__(self, parent):
        super().__init__(title="Nueva Mascota", transient_for=parent, flags=0)
        self.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                         Gtk.STOCK_OK, Gtk.ResponseType.OK)

        box = self.get_content_area()
        grid = Gtk.Grid(column_spacing=10, row_spacing=10, margin=15)
        box.add(grid)

        # Controis: Entry, ComboBox, Radio, Check
        self.ent_nome = Gtk.Entry()
        self.cmb_especie = Gtk.ComboBoxText()
        for e in ["Perro", "Gato", "Ave", "Reptil"]: self.cmb_especie.append_text(e)
        self.cmb_especie.set_active(0)

        self.rb_macho = Gtk.RadioButton.new_with_label(None, "Macho")
        self.rb_femia = Gtk.RadioButton.new_with_label_from_widget(self.rb_macho, "Hembra")
        caixa_sexo = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        caixa_sexo.pack_start(self.rb_macho, False, False, 0)
        caixa_sexo.pack_start(self.rb_femia, False, False, 0)

        self.chk_vacuna = Gtk.CheckButton(label="Vacunado/a")

        grid.attach(Gtk.Label(label="Nombre:"), 0, 0, 1, 1)
        grid.attach(self.ent_nome, 1, 0, 1, 1)
        grid.attach(Gtk.Label(label="Especie:"), 0, 1, 1, 1)
        grid.attach(self.cmb_especie, 1, 1, 1, 1)
        grid.attach(caixa_sexo, 1, 2, 1, 1)
        grid.attach(self.chk_vacuna, 1, 3, 1, 1)
        self.show_all()


class AplicacionVeterinaria(Gtk.Window):
    def __init__(self):
        super().__init__(title="Xestión Veterinaria (BD.conexion)")
        self.set_default_size(700, 450)

        # Inicialización usando o teu import específico
        self.db = ConexionBD("veterinaria.db")
        self.db.conectaBD()
        self.db.creaCursor()

        # Táboa necesaria para o CRUD
        self.db.cursor.execute("""CREATE TABLE IF NOT EXISTS mascotas
                                  (
                                      id
                                      INTEGER
                                      PRIMARY
                                      KEY
                                      AUTOINCREMENT,
                                      nome
                                      TEXT
                                      NOT
                                      NULL,
                                      especie
                                      TEXT,
                                      vacunado
                                      INTEGER,
                                      sexo
                                      TEXT
                                  )""")

        # UI con TreeView e Renderers
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=10)
        self.add(vbox)

        # Botóns CRUD
        btns = Gtk.ButtonBox(spacing=10, layout_style=Gtk.ButtonBoxStyle.START)
        btn_add = Gtk.Button(label="Añadir")
        btn_add.connect("clicked", self.on_add_clicked)
        btn_del = Gtk.Button(label="Borrar")
        btn_del.connect("clicked", self.on_del_clicked)
        btns.add(btn_add)
        btns.add(btn_del)
        vbox.pack_start(btns, False, False, 0)

        # Modelo e Vista
        self.modelo = Gtk.ListStore(int, str, str, bool, str)
        self.tree = Gtk.TreeView(model=self.modelo)
        self.configurar_taboa()

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.add(self.tree)
        vbox.pack_start(scroll, True, True, 0)

        self.cargar_datos()
        self.connect("destroy", Gtk.main_quit)
        self.show_all()

    def configurar_taboa(self):
        r_txt = Gtk.CellRendererText()
        r_tog = Gtk.CellRendererToggle()
        self.tree.append_column(Gtk.TreeViewColumn("ID", r_txt, text=0))
        self.tree.append_column(Gtk.TreeViewColumn("Nombre", r_txt, text=1))
        self.tree.append_column(Gtk.TreeViewColumn("Especie", r_txt, text=2))
        self.tree.append_column(Gtk.TreeViewColumn("Vacunado", r_tog, active=3))
        self.tree.append_column(Gtk.TreeViewColumn("Sexo", r_txt, text=4))

    def cargar_datos(self):
        self.modelo.clear()
        rexistros = self.db.consultaSenParametros("SELECT * FROM mascotas")
        if rexistros:
            for r in rexistros:
                l = list(r)
                l[3] = bool(l[3])
                self.modelo.append(l)

    def on_add_clicked(self, widget):
        diag = FormularioMascota(self)
        if diag.run() == Gtk.ResponseType.OK:
            sexo = "Macho" if diag.rb_macho.get_active() else "Femia"
            self.db.engadeRexistro("INSERT INTO mascotas (nome, especie, vacunado, sexo) VALUES (?,?,?,?)",
                                   diag.ent_nome.get_text(), diag.cmb_especie.get_active_text(),
                                   int(diag.chk_vacuna.get_active()), sexo)
            self.cargar_datos()
        diag.destroy()

    def on_del_clicked(self, widget):
        sel = self.tree.get_selection()
        mod, it = sel.get_selected()
        if it:
            msg = Gtk.MessageDialog(transient_for=self, message_type=Gtk.MessageType.WARNING,
                                    buttons=Gtk.ButtonsType.OK_CANCEL, text="¿Borrar mascota?")
            if msg.run() == Gtk.ResponseType.OK:
                self.db.borraRexistro("DELETE FROM mascotas WHERE id=?", mod[it][0])
                self.cargar_datos()
            msg.destroy()


if __name__ == "__main__":
    app = AplicacionVeterinaria()
    Gtk.main()