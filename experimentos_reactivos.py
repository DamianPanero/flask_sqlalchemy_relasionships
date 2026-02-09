#experimentos_reactivos.py
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, sessionmaker, declarative_base, relationship 
from flask import Flask, request, jsonify

app=Flask(__name__)
app.config['JSON_AS_ASCII'] = False

#SQLALquemy
db=sa.create_engine('sqlite:///lab.db')
Session=sessionmaker(bind=db)
Base=declarative_base()

class Experimento(Base):
    __tablename__="experimentos"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    nombre:Mapped[str]=mapped_column(nullable=False)
    #La clase Reactivo va entre "" porque se define despues (foward reference)
    reactivos:Mapped[list["Reactivo"]]=relationship(back_populates="experimento", cascade="all, delete-orphan")
    def __repr__(self):
        return f"<Experimento(id={self.id}, nombre={self.nombre})>"
    
    def to_dict(self,include_reactivos=False): 
        data={"id":self.id, "nombre":self.nombre}
        if include_reactivos:
            data["reactivos"]=[r.to_dict() for r in self.reactivos]
        return data

class Reactivo(Base):
    __tablename__="reactivos"
    id:Mapped[int]=mapped_column(primary_key=True, autoincrement=True)
    nombre:Mapped[str]=mapped_column(nullable=False)
    cantidad:Mapped[str]=mapped_column(nullable=False)
    experimento_id:Mapped[int]=mapped_column(sa.ForeignKey("experimentos.id"))
    experimento:Mapped[Experimento]=relationship(back_populates="reactivos") 

    def __repr__(self):
        return f"<Reactivo(id={self.id}, nombre={self.nombre})>" #solo id y nombre es suficiente, más info hace el repr muy largo
    def to_dict(self):
        return {
            "id":self.id,
            "nombre":self.nombre,
            "cantidad":self.cantidad,
            "experimento_id":self.experimento_id
        }

Base.metadata.create_all(db)

#Flask

@app.get('/experimentos')
def get_experimentos():
    with Session() as session:
        exps=session.query(Experimento).all()
        return jsonify([e.to_dict(include_reactivos=True) for e in exps]),200#Para ver los reactivos de cada experimento
    
@app.get('/experimentos/<int:exp_id>')
def get_experimento(exp_id):
    with Session() as session:
        exp=session.get(Experimento, exp_id)

        if not exp:
            return {"error":f"No se encontro el experimento con id:{exp_id}"},404
        return jsonify(exp.to_dict(include_reactivos=True)),200

@app.post('/experimentos')
def create_experimento():
    data=request.get_json()
    
    if not data or not data.get("nombre"):
        return {"error":"Se debe ingresar un nombre"}, 400
    
    try:#con el if manejo solo lo que envia el cliente, con esto manejo otros tipos de errores inesperados de la DB
        with Session() as session:
            exp=Experimento(nombre=data["nombre"])
            session.add(exp)
            session.commit()
            session.refresh(exp) #actualiza el objeto de python para que sepa que id se le asigna
            return jsonify(exp.to_dict()),201
    except Exception as e:
        return {"error":f"Error al crear experimento: {str(e)}"},500
    
@app.put('/experimentos/<int:exp_id>')
def update_experimento(exp_id):
    data=request.get_json()
    if not data or not data.get("nombre"):
        return {"error":"Se debe ingresar el nombre del experimento"},400
    try:
        with Session() as session:
            exp=session.get(Experimento,exp_id)

            if not exp:
                return {"error":f"El experimento con id:{exp_id} no se encontro"},404
            exp.nombre=data["nombre"]
            session.commit()
            session.refresh(exp)
            return jsonify(exp.to_dict()),200
    except Exception as e:
        return {"error":f"error al actualizar el experimento:{str(e)}"},500
    
@app.delete('/experimentos/<int:exp_id>')
def delete_exp(exp_id):
    try:
        with Session() as session:
            exp=session.get(Experimento,exp_id)
            if not exp:
                return {"error":"experimento no encontrado"},404
            session.delete(exp)
            session.commit()
            return {"message":"El experimento se elimino correctamente"},200
    except Exception as e:
        return {"error":f"error al eliminar el experimento:{str(e)}"},500


@app.get('/reactivos')
def get_reactivos():
    with Session() as session:
        reactivos=session.query(Reactivo).all()
        return jsonify([r.to_dict() for r in reactivos]),200

@app.get('/experimentos/<int:exp_id>/reactivos')
def get_reactivos_experimento(exp_id):
    with Session() as session:
        exp=session.get(Experimento,exp_id)
        if not exp:
            return {"error":"No se encontro el experimento"},404
        return jsonify([r.to_dict() for r in exp.reactivos]),200

@app.post('/experimentos/<int:exp_id>/reactivos')
def create_experimento_reactivo(exp_id):
    data=request.get_json()
    if not data or not data.get("nombre"):
        return {"error":"Se debe ingresar el nombre del reactivo"},400
    try:
        with Session() as session:
            exp=session.get(Experimento,exp_id)
            if not exp:
                return {"error":"El experimento no fue encontrado"},404
            reactivo=Reactivo(
                nombre=data["nombre"],
                cantidad=data["cantidad"],
                experimento_id=exp_id
            )
            session.add(reactivo)
            session.commit()
            session.refresh(reactivo)
            return jsonify(reactivo.to_dict()),201
    except Exception as e:
        return {"error":f"error al crear el reactivo: {str(e)}"}, 500
    
@app.put('/reactivos/<int:reactivo_id>')
def update_reactivos(reactivo_id):
    data=request.get_json()
    if not data or not data.get("nombre"):
        return {"error":"Se debe ingresar el nombre del reactivo"},400
    try:
        with Session() as session:
            reactivo=session.get(Reactivo,reactivo_id)
            reactivo.nombre=data["nombre"]
            reactivo.cantidad=data["cantidad"]
            session.commit()
            session.refresh(reactivo)
            return jsonify(reactivo.to_dict()),200
    except Exception as e:
        return {"error":f"error al actualizar el reactivo {str(e)}"},400
    
@app.delete('/reactivos/<int:reactivo_id>')
def delete_reactivo(reactivo_id):
    try:
        with Session() as session:
            reactivo=session.get(Reactivo,reactivo_id)
            if not reactivo:
                return {"error":f"El reactivo con id {reactivo_id} no se encontró"},404
            session.delete(reactivo)
            session.commit()
            return "",204
    except Exception as e:
        return {"error":f"Ocurrió un error al eliminar el reactivo: {str(e)}"},400
    


if __name__=="__main__":
    app.run(port=8000, debug=True)