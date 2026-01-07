# Software Architecture Design: User Registration REST API

## 1. Recommended Architecture

### **Architecture Style: Layered Architecture with Hexagonal (Ports & Adapters) Principles**

**Justification:**
- **Layered Architecture** provides clear separation of concerns, making the codebase maintainable and testable
- **Hexagonal Architecture principles** ensure the business logic is isolated from external dependencies (database, frameworks)
- **Appropriate for the scope**: Simple enough for a single endpoint but extensible for future growth
- **Testability**: Easy to mock dependencies and write unit tests
- **Security**: Clear boundaries between layers prevent security vulnerabilities from propagating
- **Future-proof**: Can easily add new endpoints, authentication mechanisms, or switch databases

---

## 2. Architectural Overview

### 2.1 High-Level Architecture Diagram

```mermaid
graph TB
    Client[Client Application]
    
    subgraph "API Layer (Presentation)"
        Controller[Registration Controller]
        Middleware[Middleware Stack]
        ErrorHandler[Global Error Handler]
    end
    
    subgraph "Application Layer (Use Cases)"
        RegUseCase[User Registration Use Case]
        Validator[Input Validator]
    end
    
    subgraph "Domain Layer (Business Logic)"
        UserEntity[User Entity]
        EmailVO[Email Value Object]
        PasswordService[Password Hashing Service]
    end
    
    subgraph "Infrastructure Layer (External)"
        UserRepo[User Repository]
        Database[(Database)]
        Logger[Logger Service]
        ConfigService[Configuration Service]
    end
    
    Client -->|HTTP POST| Middleware
    Middleware --> Controller
    Controller --> RegUseCase
    RegUseCase --> Validator
    RegUseCase --> UserEntity
    RegUseCase --> PasswordService
    RegUseCase --> UserRepo
    UserRepo --> Database
    RegUseCase --> Logger
    Controller --> ErrorHandler
    ErrorHandler --> Client
    
    style Domain Layer fill:#e1f5ff
    style Application Layer fill:#fff4e1
    style API Layer fill:#ffe1e1
    style Infrastructure Layer fill:#e1ffe1
```

---

## 3. Detailed Component Breakdown

### 3.1 Presentation Layer (API Layer)

#### **Registration Controller**
**Responsibility:** Handle HTTP requests and responses

```typescript
// Pseudo-code structure
class RegistrationController {
  constructor(
    private registrationUseCase: IRegistrationUseCase,
    private logger: ILogger
  ) {}

  async register(request: HttpRequest): Promise<HttpResponse> {
    try {
      const { email, password } = request.body;
      
      const result = await this.registrationUseCase.execute({
        email,
        password
      });
      
      return {
        statusCode: 201,
        body: {
          status: 'success',
          message: 'User registered successfully',
          userId: result.userId
        }
      };
    } catch (error) {
      throw error; // Handled by ErrorHandler
    }
  }
}
```

**Key Features:**
- Extracts data from HTTP request
- Delegates business logic to use case
- Maps domain results to HTTP responses
- Does NOT contain business logic

---

#### **Middleware Stack**

```mermaid
graph LR
    Request[Incoming Request] --> RateLimit[Rate Limiter]
    RateLimit --> CORS[CORS Handler]
    CORS --> BodyParser[Body Parser]
    BodyParser --> Sanitizer[Input Sanitizer]
    Sanitizer --> MethodCheck[HTTP Method Validator]
    MethodCheck --> Controller[Controller]
    Controller --> Response[Response]
```

**Components:**
1. **Rate Limiter**: Prevent brute-force attacks (e.g., 10 requests/min per IP)
2. **CORS Handler**: Configure allowed origins
3. **Body Parser**: Parse JSON payload
4. **Input Sanitizer**: Remove potentially malicious characters
5. **HTTP Method Validator**: Ensure only POST is allowed
6. **Request Logger**: Log incoming requests (without sensitive data)

---

#### **Global Error Handler**

```typescript
class GlobalErrorHandler {
  handle(error: Error): HttpResponse {
    if (error instanceof ValidationError) {
      return {
        statusCode: 400,
        body: {
          status: 'error',
          message: error.message,
          field: error.field
        }
      };
    }
    
    if (error instanceof DuplicateEmailError) {
      return {
        statusCode: 409,
        body: {
          status: 'error',
          message: 'Email address already registered',
          field: 'email'
        }
      };
    }
    
    // Log detailed error for debugging
    this.logger.error(error);
    
    // Return generic message to client
    return {
      statusCode: 500,
      body: {
        status: 'error',
        message: 'An error occurred during registration. Please try again later.'
      }
    };
  }
}
```

---

### 3.2 Application Layer (Use Cases)

#### **User Registration Use Case**

```typescript
interface IRegistrationUseCase {
  execute(input: RegistrationInput): Promise<RegistrationOutput>;
}

class UserRegistrationUseCase implements IRegistrationUseCase {
  constructor(
    private userRepository: IUserRepository,
    private passwordHasher: IPasswordHasher,
    private emailValidator: IEmailValidator,
    private logger: ILogger
  ) {}

  async execute(input: RegistrationInput): Promise<RegistrationOutput> {
    // 1. Validate input
    this.validateInput(input);
    
    // 2. Check for duplicate email
    const existingUser = await this.userRepository.findByEmail(input.email);
    if (existingUser) {
      throw new DuplicateEmailError('Email address already registered');
    }
    
    // 3. Hash password
    const hashedPassword = await this.passwordHasher.hash(input.password);
    
    // 4. Create user entity
    const user = User.create({
      email: input.email,
      passwordHash: hashedPassword,
      createdAt: new Date()
    });
    
    // 5. Save to repository
    const savedUser = await this.userRepository.save(user);
    
    // 6. Log success (without sensitive data)
    this.logger.info('User registered', { userId: savedUser.id });
    
    return {
      userId: savedUser.id,
      email: savedUser.email
    };
  }
  
  private validateInput(input: RegistrationInput): void {
    // Check for missing fields
    if (!input.email || input.email.trim() === '') {
      throw new ValidationError('Missing required field: email', 'email');
    }
    
    if (!input.password || input.password.trim() === '') {
      throw new ValidationError('Missing required field: password', 'password');
    }
    
    // Validate email format
    if (!this.emailValidator.isValid(input.email)) {
      throw new ValidationError('Invalid email format', 'email');
    }
  }
}
```

**Responsibilities:**
- Orchestrate the registration workflow
- Validate business rules
- Coordinate between domain and infrastructure layers
- Handle transactional logic
- Does NOT know about HTTP, databases, or frameworks

---

#### **Input Validator**

```typescript
interface IEmailValidator {
  isValid(email: string): boolean;
}

class EmailValidator implements IEmailValidator {
  private readonly EMAIL_REGEX = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
  
  isValid(email: string): boolean {
    return this.EMAIL_REGEX.test(email);
  }
}
```

---

### 3.3 Domain Layer (Business Logic)

#### **User Entity**

```typescript
class User {
  private constructor(
    public readonly id: string,
    public readonly email: string,
    public readonly passwordHash: string,
    public readonly createdAt: Date,
    public readonly isActive: boolean = true
  ) {}
  
  static create(props: {
    email: string;
    passwordHash: string;
    createdAt: Date;
  }): User {
    const id = generateUUID(); // Or use database auto-increment
    
    return new User(
      id,
      props.email.toLowerCase().trim(),
      props.passwordHash,
      props.createdAt,
      true
    );
  }
  
  // Domain methods (if needed in future)
  deactivate(): User {
    return new User(
      this.id,
      this.email,
      this.passwordHash,
      this.createdAt,
      false
    );
  }
}
```

**Key Characteristics:**
- Immutable (all fields readonly)
- Contains domain logic
- No dependencies on external frameworks
- Factory method for creation ensures valid state

---

#### **Password Hashing Service (Domain Service)**

```typescript
interface IPasswordHasher {
  hash(plainPassword: string): Promise<string>;
  verify(plainPassword: string, hash: string): Promise<boolean>;
}

class BcryptPasswordHasher implements IPasswordHasher {
  private readonly SALT_ROUNDS = 12;
  
  async hash(plainPassword: string): Promise<string> {
    return await bcrypt.hash(plainPassword, this.SALT_ROUNDS);
  }
  
  async verify(plainPassword: string, hash: string): Promise<boolean> {
    return await bcrypt.compare(plainPassword, hash);
  }
}
```

**Design Decision:**
- **Algorithm:** bcrypt (industry-standard, resistant to rainbow table attacks)
- **Salt Rounds:** 12 (balance between security and performance)
- **Interface-based:** Easy to swap implementations (e.g., Argon2 in future)

---

### 3.4 Infrastructure Layer

#### **User Repository (Port & Adapter Pattern)**

```typescript
// Port (Interface in Domain/Application Layer)
interface IUserRepository {
  findByEmail(email: string): Promise<User | null>;
  save(user: User): Promise<User>;
  findById(id: string): Promise<User | null>;
}

// Adapter (Implementation in Infrastructure Layer)
class PostgresUserRepository implements IUserRepository {
  constructor(private db: DatabaseConnection) {}
  
  async findByEmail(email: string): Promise<User | null> {
    const result = await this.db.query(
      'SELECT * FROM users WHERE email = $1',
      [email.toLowerCase()]
    );
    
    if (result.rows.length === 0) {
      return null;
    }
    
    return this.mapToEntity(result.rows[0]);
  }
  
  async save(user: User): Promise<User> {
    const result = await this.db.query(
      `INSERT INTO users (id, email, password_hash, created_at, is_active)
       VALUES ($1, $2, $3, $4, $5)
       RETURNING *`,
      [user.id, user.email, user.passwordHash, user.createdAt, user.isActive]
    );
    
    return this.mapToEntity(result.rows[0]);
  }
  
  async findById(id: string): Promise<User | null> {
    const result = await this.db.query(
      'SELECT * FROM users WHERE id = $1',
      [id]
    );
    
    return result.rows.length > 0 ? this.mapToEntity(result.rows[0]) : null;
  }
  
  private mapToEntity(row: any): User {
    return new User(
      row.id,
      row.email,
      row.password_hash,
      row.created_at,
      row.is_active
    );
  }
}
```

**Benefits of Repository Pattern:**
- Abstracts database implementation
- Easy to switch databases (Postgres → MongoDB → DynamoDB)
- Simplifies testing (mock repository)
- Centralizes data access logic

---

#### **Database Schema**

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Index for fast email lookup
CREATE UNIQUE INDEX idx_users_email ON users(LOWER(email));

-- Index for querying active users
CREATE INDEX idx_users_active ON users(is_active);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();
```

---

#### **Logger Service**

```typescript
interface ILogger {
  info(message: string, metadata?: object): void;
  error(message: string, error?: Error): void;
  warn(message: string, metadata?: object): void;
}

class WinstonLogger implements ILogger {
  private logger: winston.Logger;
  
  constructor() {
    this.logger = winston.createLogger({
      level: 'info',
      format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
      ),
      transports: [
        new winston.transports.File({ filename: 'error.log', level: 'error' }),
        new winston.transports.File({ filename: 'combined.log' })
      ]
    });
  }
  
  info(message: string, metadata?: object): void {
    this.logger.info(message, this.sanitizeMetadata(metadata));
  }
  
  error(message: string, error?: Error): void {
    this.logger.error(message, {
      error: error?.message,
      stack: error?.stack
    });
  }
  
  warn(message: string, metadata?: object): void {
    this.logger.warn(message, this.sanitizeMetadata(metadata));
  }
  
  private sanitizeMetadata(metadata?: object): object {
    // Remove sensitive fields like passwords
    if (!metadata) return {};
    
    const sanitized = { ...metadata };
    delete sanitized['password'];
    delete sanitized['passwordHash'];
    
    return sanitized;
  }
}
```

---

## 4. Design Patterns Applied

### 4.1 **Repository Pattern**
**Purpose:** Abstract data access logic  
**Benefit:** Decouples domain logic from database implementation  
**Location:** `IUserRepository` interface with `PostgresUserRepository` implementation

---

### 4.2 **Dependency Injection (DI)**
**Purpose:** Invert dependencies, improve testability  
**Benefit:** Easy to swap implementations, mock dependencies in tests  
**Example:**
```typescript
// Composition Root (main.ts or app.ts)
const db = new DatabaseConnection(config);
const userRepository = new PostgresUserRepository(db);
const passwordHasher = new BcryptPasswordHasher();
const emailValidator = new EmailValidator();
const logger = new WinstonLogger();

const registrationUseCase = new UserRegistrationUseCase(
  userRepository,
  passwordHasher,
  emailValidator,
  logger
);

const registrationController = new RegistrationController(
  registrationUseCase,
  logger
);
```

---

### 4.3 **Factory Pattern**
**Purpose:** Encapsulate object creation logic  
**Benefit:** Ensures entities are always created in valid state  
**Example:** `User.create()` static factory method

---

### 4.4 **Strategy Pattern**
**Purpose:** Define family of algorithms, make them interchangeable  
**Benefit:** Easy to switch password hashing algorithms  
**Example:** `IPasswordHasher` interface with `BcryptPasswordHasher` implementation

---

### 4.5 **Chain of Responsibility**
**Purpose:** Process requests through a chain of handlers  
**Benefit:** Modular middleware processing  
**Example:** Middleware stack (Rate Limiter → CORS → Body Parser → etc.)

---

### 4.6 **Value Object Pattern**
**Purpose:** Represent domain concepts without identity  