from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, time
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///aulacor.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Modelos de la base de datos
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='admin')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Edificio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(10), nullable=False)  # G, F, etc.
    descripcion = db.Column(db.String(100))
    aulas = db.relationship('Aula', backref='edificio', lazy=True)

class Aula(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(20), nullable=False)  # G112, G005, etc.
    edificio_id = db.Column(db.Integer, db.ForeignKey('edificio.id'), nullable=False)
    capacidad = db.Column(db.Integer)
    horarios = db.relationship('Horario', backref='aula', lazy=True)

class Docente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre_completo = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120))
    telefono = db.Column(db.String(20))
    horarios = db.relationship('Horario', backref='docente', lazy=True)

class Materia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    codigo = db.Column(db.String(20))
    curso = db.Column(db.Integer, nullable=False)  # 1, 2, 3, etc.
    horarios = db.relationship('Horario', backref='materia', lazy=True)

class Horario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    materia_id = db.Column(db.Integer, db.ForeignKey('materia.id'), nullable=False)
    docente_id = db.Column(db.Integer, db.ForeignKey('docente.id'), nullable=False)
    aula_id = db.Column(db.Integer, db.ForeignKey('aula.id'), nullable=False)
    dia_semana = db.Column(db.String(20), nullable=False)  # lunes, martes, etc.
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)
    catedra = db.Column(db.String(5), nullable=False)  # A, B, C, D
    comision = db.Column(db.Integer, nullable=False)  # 1, 2, 3
    fecha_inicio = db.Column(db.Date, nullable=False)
    fecha_fin = db.Column(db.Date, nullable=False)
    activo = db.Column(db.Boolean, default=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Rutas principales
@app.route('/')
def index():
    """Pantalla pública de horarios"""
    return render_template('horarios_publico.html')

@app.route('/api/horarios')
def api_horarios():
    """API para obtener horarios del día actual con estados basados en hora actual"""
    from datetime import datetime, timedelta
    
    hoy = date.today()
    ahora = datetime.now().time()
    dia_actual = obtener_dia_semana(hoy)
    
    horarios = db.session.query(Horario).join(Materia).join(Docente).join(Aula).join(Edificio).filter(
        Horario.dia_semana == dia_actual,
        Horario.fecha_inicio <= hoy,
        Horario.fecha_fin >= hoy,
        Horario.activo == True
    ).order_by(Horario.hora_inicio).all()
    
    horarios_data = []
    for horario in horarios:
        # Calcular estado basado en hora actual
        hora_fin_con_margen = (datetime.combine(hoy, horario.hora_fin) + timedelta(minutes=5)).time()
        
        # Determinar estado
        if ahora < horario.hora_inicio:
            estado = 'EN ESPERA'
            clase_estado = 'en-espera'
        elif horario.hora_inicio <= ahora <= horario.hora_fin:
            estado = 'EN CURSO'
            clase_estado = 'en-curso'
        elif horario.hora_fin < ahora <= hora_fin_con_margen:
            estado = 'FINALIZADA'
            clase_estado = 'finalizada'
        else:
            # Clase terminada hace más de 5 minutos, no mostrar
            continue
        
        horarios_data.append({
            'curso': horario.materia.curso,
            'materia': horario.materia.nombre,
            'docente': horario.docente.nombre_completo,
            'edificio': horario.aula.edificio.nombre,
            'aula': horario.aula.nombre,
            'hora_inicio': horario.hora_inicio.strftime('%H:%M'),
            'hora_fin': horario.hora_fin.strftime('%H:%M'),
            'catedra': horario.catedra,
            'comision': horario.comision,
            'estado': estado,
            'clase_estado': clase_estado
        })
    
    return jsonify(horarios_data)

@app.route('/api/hora-actual')
def api_hora_actual():
    """API para obtener la hora actual del servidor"""
    from datetime import datetime
    ahora = datetime.now()
    return jsonify({
        'fecha': ahora.strftime('%Y-%m-%d'),
        'hora': ahora.strftime('%H:%M:%S'),
        'dia_semana': obtener_dia_semana(ahora.date())
    })

def obtener_dia_semana(fecha):
    """Convierte número de día a nombre"""
    dias = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']
    return dias[fecha.weekday()]

# Rutas de administración
@app.route('/admin')
@login_required
def admin_dashboard():
    """Dashboard de administración"""
    total_horarios = Horario.query.filter_by(activo=True).count()
    total_materias = Materia.query.count()
    total_docentes = Docente.query.count()
    total_aulas = Aula.query.count()
    
    return render_template('admin/dashboard.html', 
                         total_horarios=total_horarios,
                         total_materias=total_materias,
                         total_docentes=total_docentes,
                         total_aulas=total_aulas)

@app.route('/admin/login', methods=['GET', 'POST'])
def login():
    """Login de administradores"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Usuario o contraseña incorrectos')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# Rutas CRUD - Materias
@app.route('/admin/materias')
@login_required
def admin_materias():
    materias = Materia.query.all()
    return render_template('admin/materias.html', materias=materias)

@app.route('/admin/materias/nueva', methods=['GET', 'POST'])
@login_required
def nueva_materia():
    if request.method == 'POST':
        materia = Materia(
            nombre=request.form['nombre'],
            codigo=request.form['codigo'],
            curso=int(request.form['curso'])
        )
        db.session.add(materia)
        db.session.commit()
        flash('Materia creada exitosamente')
        return redirect(url_for('admin_materias'))
    
    return render_template('admin/materia_form.html')

# Rutas CRUD - Docentes
@app.route('/admin/docentes')
@login_required
def admin_docentes():
    docentes = Docente.query.all()
    return render_template('admin/docentes.html', docentes=docentes)

@app.route('/admin/docentes/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_docente():
    if request.method == 'POST':
        docente = Docente(
            nombre_completo=request.form['nombre_completo'],
            email=request.form.get('email'),
            telefono=request.form.get('telefono')
        )
        db.session.add(docente)
        db.session.commit()
        flash('Docente creado exitosamente')
        return redirect(url_for('admin_docentes'))
    
    return render_template('admin/docente_form.html')

# Rutas CRUD - Aulas
@app.route('/admin/aulas')
@login_required
def admin_aulas():
    aulas = Aula.query.join(Edificio).all()
    return render_template('admin/aulas.html', aulas=aulas)

@app.route('/admin/aulas/nueva', methods=['GET', 'POST'])
@login_required
def nueva_aula():
    if request.method == 'POST':
        aula = Aula(
            nombre=request.form['nombre'],
            edificio_id=int(request.form['edificio_id']),
            capacidad=int(request.form.get('capacidad', 0))
        )
        db.session.add(aula)
        db.session.commit()
        flash('Aula creada exitosamente')
        return redirect(url_for('admin_aulas'))
    
    edificios = Edificio.query.all()
    return render_template('admin/aula_form.html', edificios=edificios)

# Rutas CRUD - Horarios
@app.route('/admin/horarios')
@login_required
def admin_horarios():
    horarios = Horario.query.join(Materia).join(Docente).join(Aula).join(Edificio).all()
    return render_template('admin/horarios.html', horarios=horarios)

@app.route('/admin/horarios/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_horario():
    if request.method == 'POST':
        horario = Horario(
            materia_id=int(request.form['materia_id']),
            docente_id=int(request.form['docente_id']),
            aula_id=int(request.form['aula_id']),
            dia_semana=request.form['dia_semana'],
            hora_inicio=datetime.strptime(request.form['hora_inicio'], '%H:%M').time(),
            hora_fin=datetime.strptime(request.form['hora_fin'], '%H:%M').time(),
            catedra=request.form['catedra'],
            comision=int(request.form['comision']),
            fecha_inicio=datetime.strptime(request.form['fecha_inicio'], '%Y-%m-%d').date(),
            fecha_fin=datetime.strptime(request.form['fecha_fin'], '%Y-%m-%d').date()
        )
        db.session.add(horario)
        db.session.commit()
        flash('Horario creado exitosamente')
        return redirect(url_for('admin_horarios'))
    
    materias = Materia.query.all()
    docentes = Docente.query.all()
    aulas = Aula.query.join(Edificio).all()
    return render_template('admin/horario_form.html', materias=materias, docentes=docentes, aulas=aulas)

def init_db():
    """Inicializar la base de datos con datos de ejemplo"""
    db.create_all()
    
    # Crear usuario administrador por defecto
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@universidad.edu')
        admin.set_password('admin123')
        db.session.add(admin)
    
    # Crear edificios
    if not Edificio.query.first():
        edificio_g = Edificio(nombre='G', descripcion='Edificio G')
        edificio_f = Edificio(nombre='F', descripcion='Edificio F')
        db.session.add(edificio_g)
        db.session.add(edificio_f)
        db.session.commit()
        
        # Crear aulas
        aulas = [
            Aula(nombre='G112', edificio_id=edificio_g.id, capacidad=40),
            Aula(nombre='G005', edificio_id=edificio_g.id, capacidad=35),
            Aula(nombre='G911', edificio_id=edificio_g.id, capacidad=30),
        ]
        for aula in aulas:
            db.session.add(aula)
    
    db.session.commit()

def crear_datos_ejemplo():
    """Crear datos de ejemplo si no existen"""
    if not Materia.query.first():
        # Crear materias de ejemplo
        materias = [
            Materia(nombre='FISICA III', codigo='FIS3', curso=2),
            Materia(nombre='GEOTECNIA I', codigo='GEOT1', curso=3),
            Materia(nombre='LENGUAJES FORMALES Y AUTOMATAS', codigo='LFA', curso=2),
        ]
        for materia in materias:
            db.session.add(materia)
        
        # Crear docentes de ejemplo
        docentes = [
            Docente(nombre_completo='CASTILLO JORGE EDUARDO'),
            Docente(nombre_completo='ABDEL MASIH JORGE ARMANDO'),
            Docente(nombre_completo='CRUZ MARÍA PÍA'),
        ]
        for docente in docentes:
            db.session.add(docente)
        
        db.session.commit()
        
        # Crear horarios de ejemplo
        from datetime import date, time, datetime
        # Obtener hora actual para crear horarios de prueba
        ahora = datetime.now()
        hora_actual = ahora.time()
        
        fisica3 = Materia.query.filter_by(codigo='FIS3').first()
        geot1 = Materia.query.filter_by(codigo='GEOT1').first()
        lfa = Materia.query.filter_by(codigo='LFA').first()
        
        castillo = Docente.query.filter_by(nombre_completo='CASTILLO JORGE EDUARDO').first()
        abdel = Docente.query.filter_by(nombre_completo='ABDEL MASIH JORGE ARMANDO').first()
        cruz = Docente.query.filter_by(nombre_completo='CRUZ MARÍA PÍA').first()
        
        aula_g112 = Aula.query.filter_by(nombre='G112').first()
        aula_g005 = Aula.query.filter_by(nombre='G005').first()
        aula_g911 = Aula.query.filter_by(nombre='G911').first()
        
        # Crear horarios para poder probar los diferentes estados
        horarios = [
            # Horarios para jueves (como en la imagen original)
            Horario(
                materia_id=fisica3.id, docente_id=castillo.id, aula_id=aula_g112.id,
                dia_semana='jueves', hora_inicio=time(12, 0), hora_fin=time(14, 0),
                catedra='B', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            Horario(
                materia_id=fisica3.id, docente_id=abdel.id, aula_id=aula_g005.id,
                dia_semana='jueves', hora_inicio=time(12, 0), hora_fin=time(14, 0),
                catedra='C', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            Horario(
                materia_id=geot1.id, docente_id=cruz.id, aula_id=aula_g911.id,
                dia_semana='jueves', hora_inicio=time(12, 0), hora_fin=time(16, 0),
                catedra='A', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            Horario(
                materia_id=lfa.id, docente_id=abdel.id, aula_id=aula_g005.id,
                dia_semana='jueves', hora_inicio=time(13, 0), hora_fin=time(14, 0),
                catedra='D', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            # Horarios para miércoles (día actual) con diferentes estados de prueba
            # Clase que ya terminó (para estado FINALIZADA)
            Horario(
                materia_id=fisica3.id, docente_id=castillo.id, aula_id=aula_g112.id,
                dia_semana='miercoles', hora_inicio=time(8, 0), hora_fin=time(10, 0),
                catedra='B', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            # Clase en curso (ajustar según hora actual)
            Horario(
                materia_id=lfa.id, docente_id=abdel.id, aula_id=aula_g005.id,
                dia_semana='miercoles', hora_inicio=time(10, 0), hora_fin=time(18, 0),
                catedra='D', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            # Clase que aún no empieza (para estado EN ESPERA)
            Horario(
                materia_id=geot1.id, docente_id=cruz.id, aula_id=aula_g911.id,
                dia_semana='miercoles', hora_inicio=time(20, 0), hora_fin=time(22, 0),
                catedra='A', comision=1, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            # Más clases para scroll
            Horario(
                materia_id=fisica3.id, docente_id=castillo.id, aula_id=aula_g112.id,
                dia_semana='miercoles', hora_inicio=time(14, 0), hora_fin=time(16, 0),
                catedra='B', comision=2, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            Horario(
                materia_id=lfa.id, docente_id=abdel.id, aula_id=aula_g005.id,
                dia_semana='miercoles', hora_inicio=time(16, 0), hora_fin=time(18, 0),
                catedra='D', comision=2, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
            Horario(
                materia_id=geot1.id, docente_id=cruz.id, aula_id=aula_g911.id,
                dia_semana='miercoles', hora_inicio=time(18, 0), hora_fin=time(20, 0),
                catedra='A', comision=2, fecha_inicio=date(2025, 8, 1), fecha_fin=date(2025, 12, 15)
            ),
        ]
        
        for horario in horarios:
            db.session.add(horario)
        
        db.session.commit()
        print("✅ Datos de ejemplo creados exitosamente!")

if __name__ == '__main__':
    with app.app_context():
        init_db()
        crear_datos_ejemplo()
    app.run(debug=True, host='0.0.0.0', port=5000)
