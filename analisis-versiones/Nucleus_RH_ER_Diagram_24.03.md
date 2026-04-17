# Nucleus RH v24.03 - Entity Relationship Diagram

## Core Database Structure

Based on analysis of the Nucleus RH v24.03 repository, here is the entity relationship diagram showing the main tables and their relationships:

```mermaid
erDiagram
    %% Core Personal Tables
    PER02_PERSONAL_EMP {
        int oi_personal_emp PK
        -- Personal employee core data
    }
    
    PER03_AFJP {
        int oi_afjp PK
        varchar c_afjp
        varchar d_afjp
        datetime f_inactivo
    }
    
    PER04_TITULOS {
        int oi_titulo PK
        varchar c_titulo
        varchar d_titulo
    }
    
    PER06_OBRAS_SOC {
        int oi_obra_social PK
        varchar c_obra_social
        varchar dc_obra_soc
        varchar d_obra_social
    }
    
    PER20_TIPOS_DOC {
        int oi_tipo_documento PK
        varchar c_tipo_documento
        varchar d_tipo_documento
    }
    
    PER31_FORMAS_PAGO {
        int oi_forma_pago PK
        varchar c_forma_pago
        varchar d_forma_pago
        int l_banco
        int l_CBU
        int l_CBU_1
        int l_cuenta
        int l_sucursal
    }
    
    %% Organization Tables
    ORG01_TIPOS_UNI {
        int oi_tipo_uni_org PK
        varchar c_tipo_uni_org
        varchar d_tipo_uni_org
    }
    
    ORG03_EMPRESAS {
        int oi_empresa PK
        -- Company data
    }
    
    ORG04_PUESTOS {
        int oi_puesto PK
        -- Position data
    }
    
    ORG05_TIPOS_EMPR {
        int oi_tipo_empresa PK
        varchar c_tipo_empresa
        varchar d_tipo_empresa
    }
    
    ORG19_LOCALIDADES {
        int oi_localidad PK
        varchar c_localidad
        varchar d_localidad
        varchar c_postal
        int oi_provincia FK
    }
    
    %% Accident/Incident Management
    ACC01_ACCIDENTES {
        int oi_accidente PK
        int oi_personal_emp FK
        datetime f_fechahora_acc
        int e_condicion_riesgo
        int oi_tipo_acc FK
        int oi_acto_inseg FK
        int oi_agente_caus FK
        int oi_condic_pelig FK
        int oi_factor_cont FK
        int oi_reg_cuerpo FK
        int oi_natur_lesion FK
        int oi_incapacidad FK
        int oi_elemento_pp FK
        int oi_ocupacion FK
        datetime f_fechahora_revis
        int e_dias_perdidos
        datetime f_fechahora_baja
        datetime f_fechahora_alta
        varchar o_accion_aconsej
        varchar o_accidente
    }
    
    ACC01_PERSONAL {
        int oi_personal_emp PK
        -- Accident-specific personal data
    }
    
    ACC01_TESTIGOS {
        int oi_testigo PK
        int oi_accidente FK
        int oi_tipo_documento FK
        int e_testigo
        varchar c_nro_documento
        varchar d_apellido
        varchar d_nombres
        varchar d_domicilio
        varchar o_testigo
    }
    
    %% Accident Reference Tables
    ACC02_ACTOS_INSEG {
        int oi_acto_inseg PK
        varchar c_acto_inseg
        varchar d_acto_inseg
    }
    
    ACC03_AGENTES_CAUS {
        int oi_agente_caus PK
        varchar c_agente_caus
        varchar d_agente_caus
    }
    
    ACC04_CONDIC_PELIG {
        int oi_condic_pelig PK
        varchar c_condic_pelig
        varchar d_condic_pelig
    }
    
    ACC05_FACTOR_CONT {
        int oi_factor_cont PK
        varchar c_factor_cont
        varchar d_factor_cont
    }
    
    ACC06_INCAPACIDAD {
        int oi_incapacidad PK
        varchar c_incapacidad
        varchar d_incapacidad
    }
    
    ACC07_NATUR_LESION {
        int oi_natur_lesion PK
        varchar c_natur_lesion
        varchar d_natur_lesion
    }
    
    ACC08_OCUPACIONES {
        int oi_ocupacion PK
        varchar c_ocupacion
        varchar d_ocupacion
    }
    
    ACC09_REG_CUERPO {
        int oi_reg_cuerpo PK
        varchar c_reg_cuerpo
        varchar d_reg_cuerpo
    }
    
    ACC10_TIPOS_ACC {
        int oi_tipo_acc PK
        varchar c_tipo_acc
        varchar d_tipo_acc
    }
    
    %% Medical Management
    MED01_ESPECIALIDAD {
        int oi_especialidad PK
        varchar c_especialidad
        varchar d_especialidad
    }
    
    MED02_EMPRESAS {
        int oi_empresa_medica PK
        varchar c_empresa_medica
        varchar d_empresa_medica
        varchar d_domicilio
        int oi_localidad FK
        varchar te_empresa
        varchar te_fax
        varchar c_nro_cuit
        varchar d_responsable
        varchar d_cargo_resp
    }
    
    MED03_MEDICOS {
        int oi_medico PK
        int oi_tipo_documento FK
        varchar c_nro_documento
        varchar d_apellido
        varchar d_nombres
        varchar d_domicilio
        int oi_localidad FK
        varchar te_particular
        int oi_especialidad FK
        int oi_empresa_medica FK
        varchar c_nro_matricula
    }
    
    MED04_ANTEC_PER {
        int oi_antec_per PK
        int oi_personal_emp FK
        int oi_antecedente FK
        datetime f_antecedente
        varchar d_valor
        varchar o_antec_per
    }
    
    MED04_HIST_CLINICA {
        int oi_consulta_per PK
        int oi_personal_emp FK
        datetime f_fechahora_cons
        int oi_motivo_consulta FK
        datetime f_baja
        datetime f_prev_alta
        datetime f_alta
        int e_dias_perdidos
        int oi_enfermedad FK
        datetime f_prox_consulta
        varchar o_consulta_per
    }
    
    MED05_MOTIVOS_CONS {
        int oi_motivo_consulta PK
        varchar c_motivo_consulta
        varchar d_motivo_consulta
    }
    
    MED06_ENFERMEDADES {
        int oi_enfermedad PK
        varchar c_enfermedad
        varchar d_enfermedad
    }
    
    MED07_LUGARES_ATEN {
        int oi_lugar_atencion PK
        varchar c_lugar_atencion
        varchar d_lugar_atencion
    }
    
    MED08_MEDICAMENTOS {
        int oi_medicamento PK
        varchar c_medicamento
        varchar d_medicamento
        varchar o_medicamento
    }
    
    %% Sanctions/Disciplinary Management
    SAN01_MOTIVOS_SANC {
        int oi_motivo_sancion PK
        varchar c_motivo_sancion
        varchar d_motivo_sancion
        varchar d_motivo_corta
        int oi_sancion FK
        int e_cant_repeticion
    }
    
    SAN02_SANCIONES {
        int oi_sancion PK
        varchar c_sancion
        varchar d_sancion
        varchar c_tipo_sancion
        boolean l_suspension
        int e_dias_suspension
        int e_dias_max_susp
        boolean l_notificacion
        varchar o_sancion
    }
    
    SAN03_PERSONAL {
        int oi_personal_emp PK FK
        -- Personal sanctions data
    }
    
    SAN03_SANCION_PER {
        int oi_sancion_per PK
        int oi_personal_emp FK
        int oi_sancion FK
        datetime f_fechahora_sanc
        int e_dias_susp_prop
        int e_dias_susp_real
        datetime f_inicio_susp
        datetime f_fin_susp
        varchar o_motivo_ajuste
        varchar c_estado
        datetime f_estado
        varchar o_sancion
    }
    
    SAN03_SUSP_PER {
        int oi_suspension_per PK
        int oi_sancion_per FK
        datetime f_fechahora_ini
        datetime f_fechahora_fin
        int e_dias_susp
        datetime f_fechahora_int
    }
    
    %% Time and Attendance
    TTA01_TIPOHORAS {
        int oi_tipo_horas PK
        -- Work hour types
    }
    
    %% Relationships
    %% Personal references
    PER02_PERSONAL_EMP ||..|| PER03_AFJP : "has"
    PER02_PERSONAL_EMP ||..|| PER04_TITULOS : "has"
    PER02_PERSONAL_EMP ||..|| PER06_OBRAS_SOC : "has"
    PER02_PERSONAL_EMP ||..|| PER20_TIPOS_DOC : "has document type"
    PER02_PERSONAL_EMP ||..|| PER31_FORMAS_PAGO : "has payment method"
    
    %% Organization references
    ORG03_EMPRESAS }|..|{ ORG01_TIPOS_UNI : "classified as"
    ORG04_PUESTOS }|..|{ ORG01_TIPOS_UNI : "classified as"
    ORG03_EMPRESAS ||..|| ORG05_TIPOS_EMPR : "classified as"
    ORG04_PUESTOS ||..|| ORG01_TIPOS_UNI : "is a"
    ORG03_EMPRESAS }|..|{ ORG19_LOCALIDADES : "located in"
    
    %% Accident references
    ACC01_ACCIDENTES ||..|| PER02_PERSONAL_EMP : "involves"
    ACC01_ACCIDENTES ||..|| ACC01_PERSONAL : "has"
    ACC01_ACCIDENTES ||..|| ACC02_ACTOS_INSEG : "involves unsafe act"
    ACC01_ACCIDENTES ||..|| ACC03_AGENTES_CAUS : "caused by agent"
    ACC01_ACCIDENTES ||..|| ACC04_CONDIC_PELIG : "due to condition"
    ACC01_ACCIDENTES ||..|| ACC05_FACTOR_CONT : "contributing factor"
    ACC01_ACCIDENTES ||..|| ACC06_INCAPACIDAD : "results in incapacity"
    ACC01_ACCIDENTES ||..|| ACC07_NATUR_LESION : "nature of lesion"
    ACC01_ACCIDENTES ||..|| ACC08_OCUPACIONES : "occupation related"
    ACC01_ACCIDENTES ||..|| ACC09_REG_CUERPO : "body part affected"
    ACC01_ACCIDENTES ||..|| ACC10_TIPOS_ACC : "type of accident"
    ACC01_ACCIDENTES ||..|| ORG07_ELEMENTOS_PP : "involves PPE"
    ACC01_TESTIGOS ||..|| ACC01_ACCIDENTES : "witness to"
    ACC01_TESTIGOS ||..|| PER20_TIPOS_DOC : "document type"
    
    %% Medical references
    MED02_EMPRESAS }|..|{ ORG19_LOCALIDADES : "located in"
    MED03_MEDICOS }|..|{ MED01_ESPECIALIDAD : "specializes in"
    MED03_MEDICOS }|..|{ MED02_EMPRESAS : "works for"
    MED03_MEDICOS }|..|{ ORG19_LOCALIDADES : "located in"
    MED03_MEDICOS }|..|{ PER20_TIPOS_DOC : "has document type"
    MED04_ANTEC_PER ||..|| PER02_PERSONAL_EMP : "belongs to"
    MED04_ANTEC_PER ||..|| MED12_ANTECEDENTES : "is antecedent of"
    MED04_HIST_CLINICA ||..|| PER02_PERSONAL_EMP : "belongs to"
    MED04_HIST_CLINICA ||..|| MED05_MOTIVOS_CONS : "reason for consultation"
    MED04_HIST_CLINICA ||..|| MED06_ENFERMEDADES : "diagnosed with"
    MED04_EXAMEN_PER ||..|| PER02_PERSONAL_EMP : "belongs to"
    MED04_MEDIC_SUMIN ||..|| MED08_MEDICAMENTOS : "prescribes"
    MED04_MEDIC_SUMIN ||..|| MED04_HIST_CLINICA : "part of consultation"
    
    %% Sanctions references
    SAN01_MOTIVOS_SANC }|..|{ SAN02_SANCIONES : "leads to"
    SAN03_PERSONAL }|..|{ PER02_PERSONAL_EMP : "applies to"
    SAN03_SANCION_PER }|..|{ SAN03_PERSONAL : "applied to"
    SAN03_SANCION_PER }|..|{ SAN01_MOTIVOS_SANC : "for reason"
    SAN03_SANCION_PER }|..|{ SAN02_SANCIONES : "is type of"
    SAN03_SUSP_PER }|..|{ SAN03_SANCION_PER : "suspension of"
    
    %% Time and Attendance (inferred from data)
    %% TTA01_TIPOHORAS would be referenced by time tracking tables
```

## Key Observations

### 1. Modular Structure
The database is clearly organized into functional modules:
- **Personal Management**: PER* tables for employee core data
- **Organization Management**: ORG* tables for company structure
- **Accident/Incident Management**: ACC* tables for workplace safety
- **Medical Management**: MED* tables for occupational health
- **Sanctions/Disciplinary**: SAN* tables for disciplinary actions
- **Time and Attendance**: TTA* tables for work schedules

### 2. Core Relationships
- **PER02_PERSONAL_EMP** serves as the central employee entity, referenced by:
  - Accident records (ACC01_ACCIDENTES, ACC01_PERSONAL)
  - Medical history (MED04_ANTEC_PER, MED04_HIST_CLINICA, MED04_EXAMEN_PER)
  - Sanctions (SAN03_PERSONAL, SAN03_SANCION_PER)
  - Various personal data tables (AFJP, titles, obras sociales, etc.)

### 3. Reference Data Patterns
Many tables follow a pattern of:
- Primary key (oi_*)
- Code (c_*) - usually varchar(30)
- Description (d_*) - usually varchar(100)
- Additional attributes as needed
- Unique constraints on code fields

### 4. Auditing and Tracking
Several tables include:
- Timestamp fields (f_fechahora_*)
- User tracking fields
- Status indicators
- Version control fields

### 5. Constraints and Indexes
- Primary keys on oi_* fields
- Unique keys (AK_) on code fields where applicable
- Foreign key relationships clearly defined
- Check constraints for validated values (seen in SAN tables)

## Notes on the Diagram

1. **Inferred Relationships**: Some relationships are inferred from field naming conventions and patterns observed in the SQL files.

2. **Table Completeness**: The diagram shows the main structural tables. Many additional tables exist for specific functionalities.

3. **XML vs SQL Discrepancy**: The XML data files (.Data.XML) contain reference data and sample records, while the SQL files contain the actual table definitions.

4. **Naming Convention**: Tables follow a pattern: 
   - `[Module][SequenceNumber][Description]`
   - Example: ACC01_ACCIDENTES (Accidents module, table 01)

5. **Missing Core Tables**: The exact definitions for PER02_PERSONAL_EMP, ORG03_EMPRESAS, etc. were not found in the sampled SQL files, but are heavily referenced by foreign keys, confirming their existence and importance.

This diagram represents the core relational structure of Nucleus RH v24.03 based on available schema information from the repository.