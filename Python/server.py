from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

def conectar_banco():
    try:
        return mysql.connector.connect(
            host='gateway01.sa-east-1.prod.aws.tidbcloud.com',       # ex: gateway01.us-east-1.prod.aws.tidbcloud.com
            port=4000,
            user='U5GyKM6bWo23WDy.root',       # ex: 2abcXYZ.root
            password='Wr1Y2tdU2Vl6mxaE',   # senha gerada no botão Connect do TiDB
            database='pathstudy',
            ssl_disabled=False
        )
    except mysql.connector.Error as err:
        print(f"\n[ERRO DE LIGAÇÃO AO MYSQL]: {err}\n")
        return None

# ============================================================
# ROTA DE LOGIN
# ============================================================
@app.route('/api/login', methods=['POST'])
def login():
    dados = request.get_json()
    email = dados.get('email')
    senha = dados.get('senha')

    conn = conectar_banco()
    if not conn:
        return jsonify({'mensagem': 'Erro crítico ao ligar à base de dados.'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT * FROM usuarios WHERE email = %s', (email,))
        usuario = cursor.fetchone()

        if not usuario:
            return jsonify({'mensagem': 'E-mail não cadastrado.'}), 404

        if usuario['senha'] != senha:
            return jsonify({'mensagem': 'Senha incorreta.'}), 401

        return jsonify({
            'mensagem': 'Login realizado com sucesso!',
            'usuario': {
                'id': usuario['id_usuario'],
                'nome': usuario['nome']
            }
        }), 200
    except mysql.connector.Error as err:
        return jsonify({'mensagem': f'Erro na consulta: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# ============================================================
# ROTA DE CADASTRO
# ============================================================
@app.route('/api/cadastro', methods=['POST'])
def cadastro():
    dados = request.get_json()
    nome = dados.get('nome')
    email = dados.get('email')
    senha = dados.get('senha')

    conn = conectar_banco()
    if not conn:
        return jsonify({'mensagem': 'Erro crítico ao ligar à base de dados.'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT id_usuario FROM usuarios WHERE email = %s', (email,))
        if cursor.fetchone():
            return jsonify({'mensagem': 'Este e-mail já está em uso.'}), 400

        sql = 'INSERT INTO usuarios (nome, email, senha) VALUES (%s, %s, %s)'
        cursor.execute(sql, (nome, email, senha))
        conn.commit()
        novo_id = cursor.lastrowid

        return jsonify({
            'mensagem': 'Conta criada com sucesso!',
            'usuario': {
                'id': novo_id,
                'nome': nome,
                'email': email
            }
        }), 201
    except mysql.connector.Error as err:
        return jsonify({'mensagem': f'Erro ao inserir dados: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# ============================================================
# ROTAS DE CURSOS E CLIQUES
# ============================================================
@app.route('/api/cursos/populares', methods=['GET'])
def cursos_populares():
    conn = conectar_banco()
    if not conn:
        return jsonify({'mensagem': 'Erro na base de dados'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT * FROM cursos ORDER BY cliques DESC LIMIT 4')
        cursos = cursor.fetchall()
        return jsonify(cursos), 200
    except Exception as e:
        return jsonify({'mensagem': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/curso/<int:id_curso>/clique', methods=['POST'])
def registrar_clique(id_curso):
    conn = conectar_banco()
    if not conn:
        return jsonify({'mensagem': 'Erro na base de dados'}), 500

    cursor = conn.cursor()
    try:
        cursor.execute('UPDATE cursos SET cliques = cliques + 1 WHERE id_curso = %s', (id_curso,))
        conn.commit()
        return jsonify({'mensagem': 'Clique computado com sucesso!'}), 200
    except Exception as e:
        return jsonify({'mensagem': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/cursos', methods=['GET'])
def listar_cursos():
    conn = conectar_banco()
    if not conn:
        return jsonify({'mensagem': 'Erro na base de dados'}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT * FROM cursos')
        cursos = cursor.fetchall()
        return jsonify(cursos), 200
    except Exception as e:
        return jsonify({'mensagem': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)