#cargar_datos_json.py
import json
import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker
from experimentos_reactivos import Base, Experimento, Reactivo, db

Session = sessionmaker(bind=db)

def cargar_desde_json(archivo='data.json'):
    with open(archivo, 'r', encoding='utf-8') as f:
        datos = json.load(f)
    
    with Session() as session:
        for exp_data in datos['experimentos']:
            # Crear experimento
            exp = Experimento(nombre=exp_data['nombre'])
            session.add(exp)
            session.flush()  # Para obtener el ID
            
            print(f"✅ Experimento: {exp.nombre} (ID: {exp.id})")
            
            # Crear reactivos
            for react_data in exp_data.get('reactivos', []):
                reactivo = Reactivo(
                    nombre=react_data['nombre'],
                    cantidad=react_data.get('cantidad'),
                    experimento_id=exp.id
                )
                session.add(reactivo)
                print(f"  ✅ Reactivo: {reactivo.nombre}")
            
        session.commit()
        print("\n✅ Todos los datos cargados exitosamente!")

if __name__ == "__main__":
    cargar_desde_json()