from fastapi import FastAPI
from pydantic import BaseModel
from pythonQEPest import QEPest, QEPestInput

app = FastAPI(
    title="WebQEPest",
    description="Calculate pesticide scores for molecules",
    version="2.0.0"
)


class QEPestRequest(BaseModel):
    name: str = ""
    mol_weight: float = 0.0
    log_p: float = 0.0
    hbond_acceptors: int = 0
    hbond_donors: int = 0
    rotatable_bonds: int = 0
    aromatic_rings: int = 0


class QEPestResponse(BaseModel):
    name: str
    qe_herb: float
    qe_fung: float
    qe_insect: float


@app.get("/")
def root():
    return {"message": "QEPest API", "version": "2.0.0", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/calculate", response_model=QEPestResponse)
def calculate(request: QEPestRequest):
    qepest = QEPest()
    qepest.initialize_coefficients()
    qepest.initialize_normalisers()

    result = qepest.compute_params(QEPestInput(
        name=request.name,
        mol_weight=request.mol_weight,
        log_p=request.log_p,
        hbond_acceptors=request.hbond_acceptors,
        hbond_donors=request.hbond_donors,
        rotatable_bonds=request.rotatable_bonds,
        aromatic_rings=request.aromatic_rings,
    ))

    return QEPestResponse(
        name=result.name,
        qe_herb=result.data.qe_herb,
        qe_fung=result.data.qe_fung,
        qe_insect=result.data.qe_insect,
    )


@app.post("/batch", response_model=list[QEPestResponse])
def calculate_batch(requests: list[QEPestRequest]):
    qepest = QEPest()
    qepest.initialize_coefficients()
    qepest.initialize_normalisers()

    results = []
    for req in requests:
        result = qepest.compute_params(QEPestInput(
            name=req.name,
            mol_weight=req.mol_weight,
            log_p=req.log_p,
            hbond_acceptors=req.hbond_acceptors,
            hbond_donors=req.hbond_donors,
            rotatable_bonds=req.rotatable_bonds,
            aromatic_rings=req.aromatic_rings,
        ))
        results.append(QEPestResponse(
            name=result.name,
            qe_herb=result.data.qe_herb,
            qe_fung=result.data.qe_fung,
            qe_insect=result.data.qe_insect,
        ))

    return results
