from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

def criar_banco():
    conn = sqlite3.connect('pedidos.db')
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            telefone TEXT,
            pedido TEXT,
            total REAL,
            hora TEXT,
            status TEXT
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            preco REAL,
            tipo TEXT
        )
    ''')

    conn.commit()
    conn.close()

criar_banco()

@app.route('/', methods=['GET', 'POST'])
def reserva():
    conn = sqlite3.connect('pedidos.db')
    c = conn.cursor()

    c.execute("SELECT nome, preco, tipo FROM itens")
    itens = [{"nome": i[0], "preco": float(i[1]), "tipo": i[2]} for i in c.fetchall()]
    conn.close()

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        telefone = request.form.get('telefone', '').strip()

        pedidos = []
        total = 0.0

        for item in itens:
            valor = request.form.get(f"quantidade_{item['nome']}", "").strip()

            try:
                qtd = float(valor) if valor else 0.0
            except:
                qtd = 0.0

            if qtd > 0:
                if item['tipo'] == 'kg':
                    pedidos.append(f"{item['nome']} {qtd}kg")
                else:
                    pedidos.append(f"{item['nome']} x{int(qtd)}")

                total += item['preco'] * qtd

        if pedidos:
            conn = sqlite3.connect('pedidos.db')
            c = conn.cursor()

            c.execute('''
                INSERT INTO pedidos (nome, telefone, pedido, total, hora, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (nome, telefone, ", ".join(pedidos), total,
                  datetime.now().strftime("%H:%M"), "Reservado"))

            conn.commit()
            conn.close()

        return redirect('/?sucesso=1')

    return render_template('reserva.html', itens=itens)


# 🔥 API TEMPO REAL
@app.route('/api/pedidos')
def api_pedidos():
    conn = sqlite3.connect('pedidos.db')
    c = conn.cursor()

    c.execute("SELECT * FROM pedidos ORDER BY id DESC")
    dados = c.fetchall()
    conn.close()

    lista = []
    for p in dados:
        try:
            total = float(p[4])
        except:
            total = 0

        lista.append({
            "id": p[0],
            "nome": p[1],
            "telefone": p[2],
            "pedido": p[3],
            "total": total,
            "hora": p[5],
            "status": p[6]
        })

    return jsonify(lista)


@app.route('/admin')
def admin():
    return render_template('admin.html')


@app.route('/novo_item', methods=['GET', 'POST'])
def novo_item():
    if request.method == 'POST':
        nome = request.form['nome']
        preco = float(request.form['preco'])
        tipo = request.form['tipo']

        conn = sqlite3.connect('pedidos.db')
        c = conn.cursor()

        c.execute("INSERT INTO itens (nome, preco, tipo) VALUES (?, ?, ?)",
                  (nome, preco, tipo))

        conn.commit()
        conn.close()

        return redirect('/admin')

    return render_template('novo_item.html')


if __name__ == '__main__':
    app.run(debug=True)