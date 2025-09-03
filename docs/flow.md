graph TD
    %% Frontend Layer
    A["Web Browser<br/>(HTML, CSS, JS)"] --> B["Frontend Application<br/>• Chat Interface<br/>• Dashboard<br/>• Profile Management"]
    
    %% API Gateway
    B --> C["Flask API Gateway<br/>• Authentication<br/>• Rate Limiting<br/>• CORS"]
    
    %% Backend Services
    C --> D["Authentication Service<br/>• JWT Tokens<br/>• User Management"]
    C --> E["Tutoring Service<br/>• Chat Processing<br/>• Session Management"]
    C --> F["Quiz Service<br/>• Question Generation<br/>• Assessment"]
    C --> G["Profile Service<br/>• Learning Analytics<br/>• Progress Tracking"]
    
    %% AI Integration
    E --> H["Gemini AI Service<br/>• Content Generation<br/>• Step-by-step Explanations<br/>• Quiz Creation"]
    F --> H
    
    %% Data Layer
    D --> I["PostgreSQL Database<br/>• User Data<br/>• Chat History<br/>• Progress Tracking"]
    E --> I
    F --> I
    G --> I
    
    %% Caching Layer
    C --> J["Redis Cache<br/>• Session Storage<br/>• API Response Cache<br/>• Rate Limiting"]
    
    %% External Services
    H --> K["Google Gemini API<br/>• AI Content Generation"]
    
    %% Style the diagram
    classDef frontend fill:#e1f5fe
    classDef backend fill:#f3e5f5
    classDef ai fill:#fff3e0
    classDef database fill:#e8f5e8
    classDef external fill:#fce4ec
    
    class A,B frontend
    class C,D,E,F,G backend
    class H ai
    class I,J database
    class K external