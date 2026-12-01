import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import os
from datetime import datetime

PASTA_PROGRAMA = os.path.dirname(os.path.abspath(__file__))
CAMINHO_BANCO = os.path.join(PASTA_PROGRAMA, "imc.db")


def criar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            endereco TEXT NOT NULL,
            altura REAL NOT NULL,
            peso REAL NOT NULL,
            imc REAL NOT NULL,
            classificacao TEXT NOT NULL,
            data_calculo TEXT NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()


def salvar_calculo(nome, endereco, altura, peso, imc, classificacao):
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO calculos
        (nome, endereco, altura, peso, imc, classificacao, data_calculo)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        nome,
        endereco,
        altura,
        peso,
        imc,
        classificacao,
        datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    ))

    conexao.commit()
    conexao.close()


def calcular():
    nome = entrada_nome.get().strip()
    endereco = entrada_endereco.get().strip()
    altura_texto = entrada_altura.get().strip()
    peso_texto = entrada_peso.get().strip()

    if not nome or not endereco or not altura_texto or not peso_texto:
        messagebox.showwarning("Atenção", "Preencha todos os campos!")
        return

    try:
        altura_cm = float(altura_texto.replace(",", "."))
        peso = float(peso_texto.replace(",", "."))
    except ValueError:
        messagebox.showerror(
            "Erro",
            "Digite valores numéricos válidos para altura e peso!"
        )
        return

    if altura_cm <= 0 or peso <= 0:
        messagebox.showerror(
            "Erro",
            "Altura e peso devem ser maiores que zero!"
        )
        return

    altura_metros = altura_cm / 100

    imc = peso / (altura_metros * altura_metros)

    if imc < 18.5:
        classificacao = "Abaixo do peso"
    elif imc < 25:
        classificacao = "Peso normal"
    elif imc < 30:
        classificacao = "Sobrepeso"
    elif imc < 35:
        classificacao = "Obesidade grau I"
    elif imc < 40:
        classificacao = "Obesidade grau II"
    else:
        classificacao = "Obesidade grau III"

    try:
        salvar_calculo(
            nome, endereco, altura_cm, peso, imc, classificacao
        )
    except sqlite3.Error as erro:
        messagebox.showerror(
            "Erro no banco de dados",
            f"Não foi possível salvar o cálculo.\n{erro}"
        )
        return

    resultado.config(
        text=f"RESULTADO\n\n"
             f"Paciente: {nome}\n"
             f"Endereço: {endereco}\n"
             f"IMC: {imc:.2f}\n"
             f"Classificação: {classificacao}"
    )

    messagebox.showinfo(
        "Cálculo salvo",
        "O IMC foi calculado e salvo no banco de dados!"
    )


def consultar_historico():
    janela_historico = tk.Toplevel(janela)
    janela_historico.title("Histórico de cálculos")
    janela_historico.geometry("950x350")
    janela_historico.resizable(True, True)

    titulo = tk.Label(
        janela_historico,
        text="Histórico de cálculos de IMC",
        font=("Arial", 14, "bold")
    )
    titulo.pack(pady=10)

    colunas = (
        "id", "nome", "endereco", "altura",
        "peso", "imc", "classificacao", "data"
    )

    tabela = ttk.Treeview(
        janela_historico,
        columns=colunas,
        show="headings"
    )

    tabela.heading("id", text="ID")
    tabela.heading("nome", text="Paciente")
    tabela.heading("endereco", text="Endereço")
    tabela.heading("altura", text="Altura (cm)")
    tabela.heading("peso", text="Peso (kg)")
    tabela.heading("imc", text="IMC")
    tabela.heading("classificacao", text="Classificação")
    tabela.heading("data", text="Data do cálculo")

    tabela.column("id", width=40, anchor="center")
    tabela.column("nome", width=130)
    tabela.column("endereco", width=180)
    tabela.column("altura", width=80, anchor="center")
    tabela.column("peso", width=70, anchor="center")
    tabela.column("imc", width=70, anchor="center")
    tabela.column("classificacao", width=130)
    tabela.column("data", width=140, anchor="center")

    barra_vertical = ttk.Scrollbar(
        janela_historico,
        orient="vertical",
        command=tabela.yview
    )
    tabela.configure(yscrollcommand=barra_vertical.set)

    tabela.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(10, 0),
        pady=5
    )
    barra_vertical.pack(side="right", fill="y", padx=(0, 10), pady=5)

    try:
        conexao = sqlite3.connect(CAMINHO_BANCO)
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT id, nome, endereco, altura, peso, imc,
                   classificacao, data_calculo
            FROM calculos
            ORDER BY id DESC
        """)

        registros = cursor.fetchall()
        conexao.close()

        for registro in registros:
            tabela.insert(
                "",
                "end",
                values=(
                    registro[0],
                    registro[1],
                    registro[2],
                    f"{registro[3]:g}",
                    f"{registro[4]:g}",
                    f"{registro[5]:.2f}",
                    registro[6],
                    registro[7]
                )
            )

        if not registros:
            messagebox.showinfo(
                "Histórico vazio",
                "Ainda não existem cálculos salvos.",
                parent=janela_historico
            )

    except sqlite3.Error as erro:
        messagebox.showerror(
            "Erro",
            f"Não foi possível consultar o histórico.\n{erro}",
            parent=janela_historico
        )


def reiniciar():
    entrada_nome.delete(0, tk.END)
    entrada_endereco.delete(0, tk.END)
    entrada_altura.delete(0, tk.END)
    entrada_peso.delete(0, tk.END)
    resultado.config(text="Resultado")


def sair():
    janela.destroy()


criar_banco()


janela = tk.Tk()
janela.title("Cálculo do IMC - Índice de Massa Corporal")
janela.geometry("780x370")
janela.resizable(False, False)


label_nome = tk.Label(janela, text="Nome do Paciente:")
label_nome.grid(row=0, column=0, padx=10, pady=12, sticky="w")

entrada_nome = tk.Entry(janela, width=55)
entrada_nome.grid(row=0, column=1, columnspan=2, padx=5, pady=12)


label_endereco = tk.Label(janela, text="Endereço Completo:")
label_endereco.grid(row=1, column=0, padx=10, pady=12, sticky="w")

entrada_endereco = tk.Entry(janela, width=55)
entrada_endereco.grid(row=1, column=1, columnspan=2, padx=5, pady=12)


label_altura = tk.Label(janela, text="Altura (cm):")
label_altura.grid(row=2, column=0, padx=10, pady=12, sticky="w")

entrada_altura = tk.Entry(janela, width=20)
entrada_altura.grid(row=2, column=1, padx=5, pady=12, sticky="w")


label_peso = tk.Label(janela, text="Peso (Kg):")
label_peso.grid(row=3, column=0, padx=10, pady=12, sticky="w")

entrada_peso = tk.Entry(janela, width=20)
entrada_peso.grid(row=3, column=1, padx=5, pady=12, sticky="w")


resultado = tk.Label(
    janela,
    text="Resultado",
    width=30,
    height=8,
    relief="solid",
    bd=1,
    font=("Arial", 10),
    justify="left",
    anchor="nw",
    padx=8,
    pady=8
)
resultado.grid(
    row=2,
    column=2,
    rowspan=2,
    padx=10,
    pady=5
)


botao_calcular = tk.Button(
    janela,
    text="Calcular",
    width=12,
    command=calcular
)
botao_calcular.grid(row=4, column=0, padx=5, pady=15)


botao_reiniciar = tk.Button(
    janela,
    text="Reiniciar",
    width=12,
    command=reiniciar
)
botao_reiniciar.grid(row=4, column=1, padx=5, pady=15)


botao_sair = tk.Button(
    janela,
    text="Sair",
    width=12,
    command=sair
)
botao_sair.grid(row=4, column=2, padx=5, pady=15)


botao_historico = tk.Button(
    janela,
    text="Histórico",
    width=12,
    command=consultar_historico
)
botao_historico.grid(row=4, column=3, padx=5, pady=15)


janela.mainloop()
