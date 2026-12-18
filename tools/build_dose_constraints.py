# block, structure, type, volume, dose, note, status, comment
C='Conventional'
rows=[]
def add(b,lst):
    for r in lst: rows.append((b,)+r)
add(C,[
('Brachial plexus','Max Dose','None','<66 Gy',1,'V',''),('Brachial plexus','Volume (%)','5%','<60 Gy',1,'V',''),
('Brainstem','Max Dose','None','<54 Gy',2,'M','Same value listed for RTOG 0615 in the compilation'),('Brainstem','Volume (%)','1%','<60 Gy','2 (1% of PTV)','U',''),
('Cochlea','Volume (%)','5%','<55 Gy',3,'V',''),('Ears (inner/middle)','Mean Dose','None','<50 Gy',4,'U',''),
('Eyes','Max Dose','None','<50 Gy',3,'U',''),('Eyes','Mean Dose','None','<35 Gy',4,'U',''),
('Glottic larynx','Mean Dose','None','<45 Gy',4,'M','Larynx 45 Gy listed for RTOG 0619/0615/0522 in the compilation'),
('Lens','Max Dose','None','<25 Gy',5,'V',''),
('Mandible','Max Dose','None','<70 Gy',2,'M','Same value listed for RTOG 0615'),('Mandible','Volume (cc)','<1cc','75 Gy',2,'M','Same value listed for RTOG 0615'),
('Optic nerves','Max Dose','None','<54 Gy',2,'U',''),('Optic nerves','Volume (%)','1%','<60 Gy','2 (1% of PTV)','U',''),
('Oral cavity','Mean Dose','None','<40 Gy','3 (excluding PTV)','V',''),
('Parotid gland (one)','Mean Dose','None','<26 Gy','6 (if sparing one)','M','Same value listed for RTOG 0619/0522/1016'),
('Parotid gland (one)','Volume (%)','50%','<30 Gy','6 (if sparing one)','M','Same value listed for RTOG 0619/0522'),
('Parotid gland (both)','Volume (cc)','<20cc','20 Gy','6 (if sparing both)','M','Same value listed for RTOG 0619/0522'),
('Temporal lobes','Max Dose','None','<60 Gy',2,'U',''),('Temporal lobes','Volume (%)','1%','<65 Gy','2 (1% of PTV)','U',''),
('T-M joint','Max Dose','None','<70 Gy',2,'M','Same value listed for RTOG 0615'),('T-M joint','Volume (cc)','<1cc','75 Gy',2,'M','Same value listed for RTOG 0615'),
('Tongue','Max Dose','None','<55 Gy',2,'U',''),('Tongue','Volume (%)','1%','<65 Gy','2 (1% of PTV)','U',''),
('Esophagus','Mean Dose','None','<35 Gy','7 (45 Gy if necessary)','U','Compilation lists mean 34 Gy for RTOG 0623/0617'),
('Esophagus','Volume (%)','15%','<54 Gy','7 (65 Gy if necessary)','U',''),('Esophagus','Volume (%)','33%','<45 Gy','7 (50 Gy if necessary)','U',''),
('Heart','Volume (%)','33%','<60 Gy',8,'V',''),('Heart','Volume (%)','67%','<45 Gy',8,'V',''),('Heart','Volume (%)','100%','<40 Gy',8,'V',''),
('Lung (right and left)','Mean Dose','None','<20 Gy','9 (lung minus GTV)','U',''),('Lung (right and left)','Volume (%)','37%','<20 Gy','9 (lung minus GTV)','V',''),
('Pharyngeal constrictor','Mean Dose','None','<54 Gy',10,'U','Source identified; thresholds not in the abstract'),
('Pharyngeal constrictor','Volume (%)','51%','<50 Gy',10,'U','Source identified; thresholds not in the abstract'),
('Pharyngeal constrictor','Volume (%)','60%','<52 Gy',10,'U','Source identified; thresholds not in the abstract'),
('Duodenum','Max Dose','None','<60 Gy',11,'U',''),('Duodenum','Volume (%)','33%','<45 Gy',11,'U',''),
('Kidney','Volume (%)','33%','<50 Gy',12,'V',''),('Kidney','Volume (%)','67%','<30 Gy',12,'V',''),('Kidney','Volume (%)','100%','<23 Gy',12,'V',''),
('Liver','Volume (%)','50%','<35 Gy',13,'V',''),('Liver','Volume (%)','100%','<30 Gy',13,'U',''),
('Small intestine','Max Dose','None','<50 Gy',14,'V',''),('Small intestine','Volume (cc)','<100cc','40 Gy',14,'V',''),
('Small intestine','Volume (cc)','<180cc','35 Gy',14,'V',''),('Small intestine','Volume (cc)','<65cc','45 Gy',14,'V',''),
('Stomach','Max Dose','None','<54 Gy',11,'U',''),('Stomach','Volume (%)','2%','<50 Gy',11,'U',''),('Stomach','Volume (%)','25%','<45 Gy',11,'U',''),
('Bladder','Volume (%)','15%','<80 Gy',15,'U',''),('Bladder','Volume (%)','25%','<75 Gy',15,'U',''),('Bladder','Volume (%)','35%','<70 Gy',15,'U',''),('Bladder','Volume (%)','50%','<65 Gy',15,'U',''),
('Femoral heads','Max Dose','None','<50 Gy',14,'V',''),('Femoral heads','Volume (%)','25%','<45 Gy',14,'V',''),('Femoral heads','Volume (%)','40%','<40 Gy',14,'V',''),
('Penile bulb','Mean Dose','None','<52.5 Gy',15,'U',''),
('Rectum','Volume (%)','15%','<75 Gy',15,'U',''),('Rectum','Volume (%)','25%','<70 Gy',15,'U','QUANTEC lists V70 <20%'),
('Rectum','Volume (%)','35%','<65 Gy',15,'U','QUANTEC lists V65 <25%'),('Rectum','Volume (%)','50%','<60 Gy',15,'U','QUANTEC lists V60 <35%'),
('Spinal cord','Max Dose','None','<45 Gy',16,'V',''),
])
# SBRT blocks: (structure,type,vol, d1,d3,d5, note)
S=[('Brachial plexus','Max Dose','None','<17.5 Gy','<24 Gy','<30.5 Gy',17),('Brachial plexus','Volume (cc)','<3cc','14 Gy','20.4 Gy','27 Gy',17),
('Brain','Volume (cc)','<10cc','10 Gy',None,None,18),
('Brainstem','Max Dose','None','<15 Gy','<23.1 Gy','<31 Gy',19),('Brainstem','Volume (cc)','<0.5cc','10 Gy','18 Gy','23 Gy',19),
('Cochlea','Max Dose','None','<9 Gy','<17.1 Gy','<25 Gy',20),
('Optic nerves','Max Dose','None','<10 Gy','<17.4 Gy','<25 Gy',21),('Optic nerves','Volume (cc)','<0.2cc','8 Gy','15.3 Gy','23 Gy',21),
('Bronchus','Max Dose','None','<13.3 Gy','<23.1 Gy','<33 Gy',22),('Bronchus','Volume (cc)','<0.5cc','12.4 Gy','18.9 Gy','21 Gy',22),
('Esophagus','Max Dose','None','<15.4 Gy','<25.2 Gy','<35 Gy',23),('Esophagus','Volume (cc)','<5cc','11.9 Gy','17.7 Gy','19.5 Gy',23),
('Great vessels','Max Dose','None','<37 Gy','<45 Gy','<53 Gy',24),('Great vessels','Volume (cc)','<10cc','31 Gy','39 Gy','47 Gy',24),
('Heart','Max Dose','None','<22 Gy','<30 Gy','<38 Gy',25),('Heart','Volume (cc)','<15cc','16 Gy','24 Gy','32 Gy',25),
('Lung (right and left)','Vol. to Spare','>1000cc','7.4 Gy','12.4 Gy','13.5 Gy',26),('Lung (right and left)','Vol. to Spare','>1500cc','7 Gy','11.6 Gy','12.5 Gy',27),
('Rib','Max Dose','None','<30 Gy','<36.9 Gy','<43 Gy',28),('Rib','Volume (cc)','<1cc','22 Gy','28.8 Gy','35 Gy',28),('Rib','Volume (cc)','<30cc',None,'30 Gy',None,28),
('Trachea','Max Dose','None','<20.2 Gy','<30 Gy','<40 Gy',23),('Trachea','Volume (cc)','<4cc','10.5 Gy','15 Gy','16.5 Gy',23),
('Colon','Max Dose','None','<18.4 Gy','<28.2 Gy','<38 Gy',29),('Colon','Volume (cc)','<20cc','14.3 Gy','24 Gy','25 Gy',29),
('Duodenum','Max Dose','None','<12.4 Gy','<22.2 Gy','<32 Gy',30),('Duodenum','Volume (cc)','<10cc','9 Gy','11.4 Gy','12.5 Gy',30),('Duodenum','Volume (cc)','<5cc','11.2 Gy','16.5 Gy','18 Gy',30),
('Jejunum/ileum','Max Dose','None','<15.4 Gy','<25.2 Gy','<35 Gy',31),('Jejunum/ileum','Volume (cc)','<5cc','11.9 Gy','17.7 Gy','19.5 Gy',31),
('Liver','Vol. to Spare','>700cc','9.1 Gy','19.2 Gy','21 Gy',32),('Renal cortex (right and left)','Vol. to Spare','>200cc','8.4 Gy','16 Gy','17.5 Gy',33),
('Renal hilum/vascular trunk','Volume (%)','66%','<10.6 Gy','<18.6 Gy','<23 Gy',34),
('Stomach','Max Dose','None','<12.4 Gy','<22.2 Gy','<32 Gy',35),('Stomach','Volume (cc)','<10cc','11.2 Gy','16.5 Gy','18 Gy',35),
('Bladder wall','Max Dose','None','<18.4 Gy','<28.2 Gy','<38 Gy',36),('Bladder wall','Volume (cc)','<15cc','11.4 Gy','16.8 Gy','18.3 Gy',36),
('Cauda equina','Max Dose','None','<16 Gy','<24 Gy','<32 Gy',21),('Cauda equina','Volume (cc)','<5cc','14 Gy','21.9 Gy','30 Gy',21),
('Femoral heads','Volume (cc)','<10cc','14 Gy','21.9 Gy','30 Gy',37),
('Penile bulb','Max Dose','None','<34 Gy','<42 Gy','<50 Gy',38),('Penile bulb','Volume (cc)','<3cc','14 Gy','21.9 Gy','30 Gy',38),
('Rectum','Max Dose','None','<18.4 Gy','<28.2 Gy','<38 Gy',39),('Rectum','Volume (cc)','<20cc','14.3 Gy','24 Gy','25 Gy',39),
('Sacral plexus','Max Dose','None','<16 Gy','<24 Gy','<32 Gy',17),('Sacral plexus','Volume (cc)','<5cc','14.4 Gy','22.5 Gy','30 Gy',17),
('Skin','Max Dose','None','<26 Gy','<33 Gy','<39.5 Gy',30),('Skin','Volume (cc)','<10cc','23 Gy','30 Gy','36.5 Gy',30),
('Spinal cord','Max Dose','None','<14 Gy','<21.9 Gy','<30 Gy',40),('Spinal cord','Volume (cc)','<0.35cc','10 Gy','18 Gy','23 Gy',40),('Spinal cord','Volume (cc)','<1.2cc','7 Gy','12.3 Gy','14.5 Gy',40)]
for b,i in [('1 fx SRS',3),('3 fx SBRT',4),('5 fx SBRT',5)]:
    for s in S:
        if s[i] is None: continue
        st,cm='V',''
        if s[0]=='Brain': st,cm='U','Source identified (10 Gy volume linked to necrosis); threshold not in the abstract'
        if s[0].startswith('Renal hilum') and i==4: cm='Secondary copy of TG-101 places 18.6 Gy in another column; 18.6 Gy = 6.2 Gy x 3 follows the table pattern'
        rows.append((b,s[0],s[1],s[2],s[i],s[6],st,cm))
NOTES={1:'RTOG 0619',2:'RTOG 0225, use either max dose or volume',3:'RTOG 0615',4:'RTOG 0225',5:'RTOG 0615, cataracts',6:'RTOG 0912, xerostomia',7:'RTOG 0920',8:'RTOG 0623',9:'RTOG 0623, clinical pneumonitis',10:'Caglar et al., IJROBP 72, 1110-1118 (2008)',11:'Spalding et al., Med Phys 34, 521-529 (2007)',12:'RTOG 0436, renal insufficiency',13:'RTOG 0436, clinical hepatitis',14:'RTOG 0822',15:'RTOG 0126',16:'RTOG 0623, myelitis',17:'TG-101, neuropathy',18:'Chin et al., J Neurosurg 94, 899-904 (2001)',19:'TG-101, cranial neuropathy',20:'TG-101, hearing loss',21:'TG-101, neuritis',22:'TG-101, stenosis with atelectasis',23:'TG-101, stenosis/fistula',24:'TG-101, aneurysm',25:'TG-101, pericarditis',26:'TG-101, pneumonitis',27:'TG-101, basic lung function',28:'TG-101, pain or fracture',29:'TG-101, colitis/fistula',30:'TG-101, ulceration',31:'TG-101, enteritis/obstruction',32:'TG-101, basic liver function',33:'TG-101, basic renal function',34:'TG-101, malignant hypertension',35:'TG-101, ulceration/fistula',36:'TG-101, cystitis/fistula',37:'TG-101, necrosis',38:'TG-101, impotence',39:'TG-101, proctitis/fistula',40:'TG-101, myelitis'}
import json, collections
print(len(rows), collections.Counter(r[0] for r in rows), collections.Counter(r[6] for r in rows))
open('dc.js','w').write('const DC_NOTES='+json.dumps({str(k):v for k,v in NOTES.items()})+';\nconst DC_ROWS='+json.dumps([list(r) for r in rows],ensure_ascii=False)+';\n')
