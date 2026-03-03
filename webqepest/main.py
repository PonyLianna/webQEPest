from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
from pydantic import BaseModel
from typing import Optional
from pythonQEPest import QEPest, QEPestInput
from rdkit import Chem
from rdkit.Chem import Descriptors, Lipinski

app = FastAPI(
    title="WebQEPest",
    description="Calculate pesticide scores for molecules",
    version="2.0.0"
)

templates = Jinja2Templates(directory="templates")


def smiles_to_descriptors(smiles: str) -> dict:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    
    return {
        "mol_weight": Descriptors.MolWt(mol),
        "log_p": Descriptors.MolLogP(mol),
        "hbond_acceptors": Lipinski.NumHAcceptors(mol),
        "hbond_donors": Lipinski.NumHDonors(mol),
        "rotatable_bonds": Lipinski.NumRotatableBonds(mol),
        "aromatic_rings": Lipinski.NumAromaticRings(mol),
    }


class QEPestRequest(BaseModel):
    name: str = ""
    smiles: Optional[str] = None
    mol_weight: float = 0.0
    log_p: float = 0.0
    hbond_acceptors: int = 0
    hbond_donors: int = 0
    rotatable_bonds: int = 0
    aromatic_rings: int = 0


class DescriptorsInfo(BaseModel):
    mol_weight: float
    log_p: float
    hbond_acceptors: int
    hbond_donors: int
    rotatable_bonds: int
    aromatic_rings: int


class QEPestResponse(BaseModel):
    name: str
    smiles: Optional[str] = None
    qe_herb: float
    qe_fung: float
    qe_insect: float
    descriptors: Optional[DescriptorsInfo] = None


@app.get("/api")
def api_info():
    return {"message": "QEPest API", "version": "2.0.0", "docs": "/docs"}


@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/ui", response_class=HTMLResponse)
def ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/calculate", response_model=QEPestResponse)
def calculate(request: QEPestRequest):
    qepest = QEPest()
    qepest.initialize_coefficients()
    qepest.initialize_normalisers()
    
    smiles = request.smiles
    if smiles:
        desc = smiles_to_descriptors(smiles)
        name = request.name or Chem.MolToSmiles(Chem.MolFromSmiles(smiles))
    else:
        desc = {
            "mol_weight": request.mol_weight,
            "log_p": request.log_p,
            "hbond_acceptors": request.hbond_acceptors,
            "hbond_donors": request.hbond_donors,
            "rotatable_bonds": request.rotatable_bonds,
            "aromatic_rings": request.aromatic_rings,
        }
        name = request.name
    
    result = qepest.compute_params(QEPestInput(
        name=name,
        mol_weight=desc["mol_weight"],
        log_p=desc["log_p"],
        hbond_acceptors=desc["hbond_acceptors"],
        hbond_donors=desc["hbond_donors"],
        rotatable_bonds=desc["rotatable_bonds"],
        aromatic_rings=desc["aromatic_rings"],
    ))
    
    return QEPestResponse(
        name=result.name,
        smiles=smiles,
        qe_herb=result.data.qe_herb,
        qe_fung=result.data.qe_fung,
        qe_insect=result.data.qe_insect,
        descriptors=DescriptorsInfo(**desc) if not smiles else None,
    )


@app.post("/batch", response_model=list[QEPestResponse])
def calculate_batch(requests: list[QEPestRequest]):
    qepest = QEPest()
    qepest.initialize_coefficients()
    qepest.initialize_normalisers()

    results = []
    for req in requests:
        smiles = req.smiles
        if smiles:
            desc = smiles_to_descriptors(smiles)
            name = req.name or Chem.MolToSmiles(Chem.MolFromSmiles(smiles))
        else:
            desc = {
                "mol_weight": req.mol_weight,
                "log_p": req.log_p,
                "hbond_acceptors": req.hbond_acceptors,
                "hbond_donors": req.hbond_donors,
                "rotatable_bonds": req.rotatable_bonds,
                "aromatic_rings": req.aromatic_rings,
            }
            name = req.name
        
        result = qepest.compute_params(QEPestInput(
            name=name,
            mol_weight=desc["mol_weight"],
            log_p=desc["log_p"],
            hbond_acceptors=desc["hbond_acceptors"],
            hbond_donors=desc["hbond_donors"],
            rotatable_bonds=desc["rotatable_bonds"],
            aromatic_rings=desc["aromatic_rings"],
        ))
        results.append(QEPestResponse(
            name=result.name,
            smiles=smiles,
            qe_herb=result.data.qe_herb,
            qe_fung=result.data.qe_fung,
            qe_insect=result.data.qe_insect,
        ))

    return results
