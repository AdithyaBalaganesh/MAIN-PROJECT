# Create a comprehensive system architecture diagram for Spam Call Detection MCP system
diagram_code = 
flowchart TD
    %% Data Sources Layer (light blue)
    subgraph DS[" Data Sources Layer "]
        FTC["FTC Robocall<br/>Dataset"]
        TELE["TeleAntiFraud-28k<br/>Dataset"]
        SYNTH["Synthetic Data<br/>Generation"]
        REAL["Real-time Call<br/>Input"]
    end
    
    %% Data Processing Layer (green)
    subgraph DP[" Data Processing Layer "]
        DM["Dataset Manager"]
        AF["Audio Feature<br/>Extraction"]
        TP["Text<br/>Preprocessing"]
        PP["Privacy<br/>Anonymization"]
    end
    
    %% AI/ML Layer (purple)
    subgraph ML[" AI/ML Models Layer "]
        BERT["BERT<br/>Transformer"]
        XGB["XGBoost"]
        NN["Neural<br/>Networks"]
        ENS["Ensemble<br/>Models"]
    end
    
    %% Agentic AI Layer (orange)
    subgraph AG[" Agentic AI Layer "]
        COORD["Coordinator<br/>Agent"]
        AUDIO["Audio Analyzer<br/>Agent"]
        TEXT["Text Analyzer<br/>Agent"]
        THREAT["Threat Assessor<br/>Agent"]
        DATA["Data Manager<br/>Agent"]
    end
    
    %% MCP Server Layer (red)
    subgraph MCP[" MCP Server Layer "]
        AT["Audio Analysis<br/>Tools"]
        TT["Text Analysis<br/>Tools"]
        BL["Blacklist<br/>Management"]
        STATS["Statistics<br/>API"]
    end
    
    %% User Interface Layer (yellow)
    subgraph UI[" User Interface Layer "]
        DASH["Interactive<br/>Dashboard"]
        RTA["Real-time<br/>Analysis"]
        PC["Privacy Control<br/>Center"]
        MON["System<br/>Monitoring"]
    end
    
    %% Data Flow Connections
    FTC --> DM
    TELE --> DM
    SYNTH --> DM
    REAL --> AF
    REAL --> TP
    
    DM --> AF
    DM --> TP
    AF --> PP
    TP --> PP
    
    PP --> BERT
    PP --> XGB
    PP --> NN
    AF --> XGB
    AF --> NN
    BERT --> ENS
    XGB --> ENS
    NN --> ENS
    
    ENS --> COORD
    COORD --> AUDIO
    COORD --> TEXT
    COORD --> THREAT
    COORD --> DATA
    
    AUDIO --> AT
    TEXT --> TT
    THREAT --> BL
    DATA --> STATS
    
    AT --> DASH
    TT --> RTA
    BL --> PC
    STATS --> MON
    
    %% Styling
    classDef dataSource fill:#ADD8E6,stroke:#333,stroke-width:2px
    classDef processing fill:#90EE90,stroke:#333,stroke-width:2px
    classDef aiml fill:#DDA0DD,stroke:#333,stroke-width:2px
    classDef agentic fill:#FFA500,stroke:#333,stroke-width:2px
    classDef mcpserver fill:#FF6B6B,stroke:#333,stroke-width:2px
    classDef interface fill:#FFFF99,stroke:#333,stroke-width:2px
    
    class FTC,TELE,SYNTH,REAL dataSource
    class DM,AF,TP,PP processing
    class BERT,XGB,NN,ENS aiml
    class COORD,AUDIO,TEXT,THREAT,DATA agentic
    class AT,TT,BL,STATS mcpserver
    class DASH,RTA,PC,MON interface


# Create the mermaid diagram
png_file, svg_file = create_mermaid_diagram(
    diagram_code, 
    'spam_detection_architecture.png',
    'spam_detection_architecture.svg',
    width=1400,
    height=1000
)

print(f"System architecture diagram saved as: {png_file} and {svg_file}")