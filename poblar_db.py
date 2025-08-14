"""
Script para poblar la base de datos con datos de ejemplo
"""

from app import app, db, User, Edificio, Aula, Docente, Materia, Horario
from datetime import date, time

def poblar_base_datos():
    with app.app_context():
        # Crear tablas
        db.create_all()
        
        # Verificar si ya hay datos
        if User.query.first():
            print("La base de datos ya tiene datos.")
            return
        
        print("Poblando la base de datos con datos de ejemplo...")
        
        # Crear usuario administrador
        admin = User(username='admin', email='admin@universidad.edu.ar')
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Crear edificios
        edificio_g = Edificio(nombre='G', descripcion='Edificio G - Principal')
        edificio_f = Edificio(nombre='F', descripcion='Edificio F - Laboratorios')
        db.session.add(edificio_g)
        db.session.add(edificio_f)
        db.session.commit()
        
        # Crear aulas
        aulas_data = [
            ('G112', edificio_g.id, 40),
            ('G005', edificio_g.id, 35),
            ('G911', edificio_g.id, 30),
            ('F201', edificio_f.id, 25),
            ('F105', edificio_f.id, 30),
        ]
        
        for nombre, edificio_id, capacidad in aulas_data:
            aula = Aula(nombre=nombre, edificio_id=edificio_id, capacidad=capacidad)
            db.session.add(aula)
        
        db.session.commit()
        
        # Crear docentes
        docentes_data = [
            'CASTILLO JORGE EDUARDO',
            'ABDEL MASIH JORGE ARMANDO',
            'CRUZ MARÍA PÍA',
            'RODRIGUEZ CARLOS ALBERTO',
            'MARTINEZ ANA LUCIA',
            'FERNANDEZ MIGUEL ANGEL',
            'LOPEZ PATRICIA ELENA'
        ]
        
        for nombre in docentes_data:
            docente = Docente(nombre_completo=nombre)
            db.session.add(docente)
        
        db.session.commit()
        
        # Crear materias
        materias_data = [
            ('FISICA III', 'FIS3', 2),
            ('GEOTECNIA I', 'GEOT1', 3),
            ('LENGUAJES FORMALES Y AUTOMATAS', 'LFA', 2),
            ('MATEMATICA I', 'MAT1', 1),
            ('PROGRAMACION I', 'PROG1', 1),
            ('ESTRUCTURAS DE DATOS', 'ED', 2),
            ('BASE DE DATOS', 'BD', 3)
        ]
        
        for nombre, codigo, curso in materias_data:
            materia = Materia(nombre=nombre, codigo=codigo, curso=curso)
            db.session.add(materia)
        
        db.session.commit()
        
        # Crear horarios de ejemplo
        # Obtener IDs de los registros creados
        fisica3 = Materia.query.filter_by(codigo='FIS3').first()
        geot1 = Materia.query.filter_by(codigo='GEOT1').first()
        lfa = Materia.query.filter_by(codigo='LFA').first()
        
        castillo = Docente.query.filter_by(nombre_completo='CASTILLO JORGE EDUARDO').first()
        abdel = Docente.query.filter_by(nombre_completo='ABDEL MASIH JORGE ARMANDO').first()
        cruz = Docente.query.filter_by(nombre_completo='CRUZ MARÍA PÍA').first()
        
        aula_g112 = Aula.query.filter_by(nombre='G112').first()
        aula_g005 = Aula.query.filter_by(nombre='G005').first()
        aula_g911 = Aula.query.filter_by(nombre='G911').first()
        
        # Horarios de ejemplo basados en la imagen
        horarios_ejemplo = [
            # Jueves 14 de agosto (ejemplo de la imagen)
            {
                'materia_id': fisica3.id,
                'docente_id': castillo.id,
                'aula_id': aula_g112.id,
                'dia_semana': 'jueves',
                'hora_inicio': time(12, 0),
                'hora_fin': time(14, 0),
                'catedra': 'B',
                'comision': 1,
                'fecha_inicio': date(2025, 8, 1),
                'fecha_fin': date(2025, 12, 15)
            },
            {
                'materia_id': fisica3.id,
                'docente_id': abdel.id,
                'aula_id': aula_g005.id,
                'dia_semana': 'jueves',
                'hora_inicio': time(12, 0),
                'hora_fin': time(14, 0),
                'catedra': 'C',
                'comision': 1,
                'fecha_inicio': date(2025, 8, 1),
                'fecha_fin': date(2025, 12, 15)
            },
            {
                'materia_id': geot1.id,
                'docente_id': cruz.id,
                'aula_id': aula_g911.id,
                'dia_semana': 'jueves',
                'hora_inicio': time(12, 0),
                'hora_fin': time(16, 0),
                'catedra': 'A',
                'comision': 1,
                'fecha_inicio': date(2025, 8, 1),
                'fecha_fin': date(2025, 12, 15)
            },
            {
                'materia_id': lfa.id,
                'docente_id': castillo.id,
                'aula_id': aula_g112.id,
                'dia_semana': 'jueves',
                'hora_inicio': time(13, 0),
                'hora_fin': time(14, 0),
                'catedra': 'D',
                'comision': 1,
                'fecha_inicio': date(2025, 8, 1),
                'fecha_fin': date(2025, 12, 15)
            }
        ]
        
        for horario_data in horarios_ejemplo:
            horario = Horario(**horario_data)
            db.session.add(horario)
        
        db.session.commit()
        
        print("✅ Base de datos poblada exitosamente!")
        print("📋 Datos creados:")
        print(f"   - Usuarios: {User.query.count()}")
        print(f"   - Edificios: {Edificio.query.count()}")
        print(f"   - Aulas: {Aula.query.count()}")
        print(f"   - Docentes: {Docente.query.count()}")
        print(f"   - Materias: {Materia.query.count()}")
        print(f"   - Horarios: {Horario.query.count()}")
        print("\n🔐 Credenciales de administrador:")
        print("   Usuario: admin")
        print("   Contraseña: admin123")

if __name__ == '__main__':
    poblar_base_datos()
