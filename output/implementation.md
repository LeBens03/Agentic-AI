# User Registration REST API - Complete Implementation

## 1. Project Structure

```
user-registration-api/
├── src/
│   ├── domain/
│   │   ├── entities/
│   │   │   └── User.ts
│   │   ├── services/
│   │   │   └── IPasswordHasher.ts
│   │   └── errors/
│   │       ├── ValidationError.ts
│   │       └── DuplicateEmailError.ts
│   ├── application/
│   │   ├── use-cases/
│   │   │   └── UserRegistrationUseCase.ts
│   │   ├── interfaces/
│   │   │   ├── IRegistrationUseCase.ts
│   │   │   ├── IUserRepository.ts
│   │   │   ├── IEmailValidator.ts
│   │   │   └── ILogger.ts
│   │   └── dto/
│   │       ├── RegistrationInput.ts
│   │       └── RegistrationOutput.ts
│   ├── infrastructure/
│   │   ├── database/
│   │   │   ├── DatabaseConnection.ts
│   │   │   ├── PostgresUserRepository.ts
│   │   │   └── migrations/
│   │   │       └── 001_create_users_table.sql
│   │   ├── security/
│   │   │   └── BcryptPasswordHasher.ts
│   │   ├── validation/
│   │   │   └── EmailValidator.ts
│   │   └── logging/
│   │       └── WinstonLogger.ts
│   ├── presentation/
│   │   ├── controllers/
│   │   │   └── RegistrationController.ts
│   │   ├── middleware/
│   │   │   ├── errorHandler.ts
│   │   │   ├── rateLimiter.ts
│   │   │   ├── sanitizer.ts
│   │   │   └── methodValidator.ts
│   │   └── routes/
│   │       └── registrationRoutes.ts
│   ├── config/
│   │   └── config.ts
│   ├── app.ts
│   └── server.ts
├── tests/
│   ├── unit/
│   │   ├── domain/
│   │   ├── application/
│   │   └── infrastructure/
│   └── integration/
│       └── registration.test.ts
├── package.json
├── tsconfig.json
├── .env.example
└── README.md
```

---

## 2. Implementation Files

### 2.1 Domain Layer

#### `src/domain/entities/User.ts`

```typescript
import { v4 as uuidv4 } from 'uuid';

export class User {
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
    const id = uuidv4();
    
    return new User(
      id,
      props.email.toLowerCase().trim(),
      props.passwordHash,
      props.createdAt,
      true
    );
  }

  static reconstitute(props: {
    id: string;
    email: string;
    passwordHash: string;
    createdAt: Date;
    isActive: boolean;
  }): User {
    return new User(
      props.id,
      props.email,
      props.passwordHash,
      props.createdAt,
      props.isActive
    );
  }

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

#### `src/domain/services/IPasswordHasher.ts`

```typescript
export interface IPasswordHasher {
  hash(plainPassword: string): Promise<string>;
  verify(plainPassword: string, hash: string): Promise<boolean>;
}
```

#### `src/domain/errors/ValidationError.ts`

```typescript
export class ValidationError extends Error {
  constructor(
    message: string,
    public readonly field: string
  ) {
    super(message);
    this.name = 'ValidationError';
    Object.setPrototypeOf(this, ValidationError.prototype);
  }
}
```

#### `src/domain/errors/DuplicateEmailError.ts`

```typescript
export class DuplicateEmailError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'DuplicateEmailError';
    Object.setPrototypeOf(this, DuplicateEmailError.prototype);
  }
}
```

---

### 2.2 Application Layer

#### `src/application/dto/RegistrationInput.ts`

```typescript
export interface RegistrationInput {
  email: string;
  password: string;
}
```

#### `src/application/dto/RegistrationOutput.ts`

```typescript
export interface RegistrationOutput {
  userId: string;
  email: string;
}
```

#### `src/application/interfaces/IRegistrationUseCase.ts`

```typescript
import { RegistrationInput } from '../dto/RegistrationInput';
import { RegistrationOutput } from '../dto/RegistrationOutput';

export interface IRegistrationUseCase {
  execute(input: RegistrationInput): Promise<RegistrationOutput>;
}
```

#### `src/application/interfaces/IUserRepository.ts`

```typescript
import { User } from '../../domain/entities/User';

export interface IUserRepository {
  findByEmail(email: string): Promise<User | null>;
  save(user: User): Promise<User>;
  findById(id: string): Promise<User | null>;
}
```

#### `src/application/interfaces/IEmailValidator.ts`

```typescript
export interface IEmailValidator {
  isValid(email: string): boolean;
}
```

#### `src/application/interfaces/ILogger.ts`

```typescript
export interface ILogger {
  info(message: string, metadata?: object): void;
  error(message: string, error?: Error): void;
  warn(message: string, metadata?: object): void;
}
```

#### `src/application/use-cases/UserRegistrationUseCase.ts`

```typescript
import { IRegistrationUseCase } from '../interfaces/IRegistrationUseCase';
import { IUserRepository } from '../interfaces/IUserRepository';
import { IPasswordHasher } from '../../domain/services/IPasswordHasher';
import { IEmailValidator } from '../interfaces/IEmailValidator';
import { ILogger } from '../interfaces/ILogger';
import { RegistrationInput } from '../dto/RegistrationInput';
import { RegistrationOutput } from '../dto/RegistrationOutput';
import { User } from '../../domain/entities/User';
import { ValidationError } from '../../domain/errors/ValidationError';
import { DuplicateEmailError } from '../../domain/errors/DuplicateEmailError';

export class UserRegistrationUseCase implements IRegistrationUseCase {
  constructor(
    private readonly userRepository: IUserRepository,
    private readonly passwordHasher: IPasswordHasher,
    private readonly emailValidator: IEmailValidator,
    private readonly logger: ILogger
  ) {}

  async execute(input: RegistrationInput): Promise<RegistrationOutput> {
    try {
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
      this.logger.info('User registered successfully', { 
        userId: savedUser.id,
        email: savedUser.email
      });
      
      return {
        userId: savedUser.id,
        email: savedUser.email
      };
    } catch (error) {
      // Log error and re-throw
      if (error instanceof ValidationError || error instanceof DuplicateEmailError) {
        this.logger.warn('Registration validation failed', { 
          error: error.message 
        });
      } else {
        this.logger.error('Unexpected error during registration', error as Error);
      }
      throw error;
    }
  }
  
  private validateInput(input: RegistrationInput): void {
    // Check for missing or empty email
    if (!input.email || input.email.trim() === '') {
      throw new ValidationError('Missing required field: email', 'email');
    }
    
    // Check for missing or empty password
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

---

### 2.3 Infrastructure Layer

#### `src/infrastructure/database/DatabaseConnection.ts`

```typescript
import { Pool, PoolClient, QueryResult } from 'pg';
import { ILogger } from '../../application/interfaces/ILogger';

export interface DatabaseConfig {
  host: string;
  port: number;
  database: string;
  user: string;
  password: string;
  max?: number;
  idleTimeoutMillis?: number;
  connectionTimeoutMillis?: number;
}

export class DatabaseConnection {
  private pool: Pool;

  constructor(
    private readonly config: DatabaseConfig,
    private readonly logger: ILogger
  ) {
    this.pool = new Pool({
      host: config.host,
      port: config.port,
      database: config.database,
      user: config.user,
      password: config.password,
      max: config.max || 20,
      idleTimeoutMillis: config.idleTimeoutMillis || 30000,
      connectionTimeoutMillis: config.connectionTimeoutMillis || 2000,
    });

    this.pool.on('error', (err) => {
      this.logger.error('Unexpected database pool error', err);
    });

    this.logger.info('Database connection pool initialized');
  }

  async query(text: string, params?: any[]): Promise<QueryResult> {
    const start = Date.now();
    try {
      const result = await this.pool.query(text, params);
      const duration = Date.now() - start;
      
      this.logger.info('Executed query', {
        duration,
        rows: result.rowCount
      });
      
      return result;
    } catch (error) {
      this.logger.error('Query execution failed', error as Error);
      throw error;
    }
  }

  async getClient(): Promise<PoolClient> {
    return await this.pool.connect();
  }

  async close(): Promise<void> {
    await this.pool.end();
    this.logger.info('Database connection pool closed');
  }
}
```

#### `src/infrastructure/database/PostgresUserRepository.ts`

```typescript
import { IUserRepository } from '../../application/interfaces/IUserRepository';
import { User } from '../../domain/entities/User';
import { DatabaseConnection } from './DatabaseConnection';
import { ILogger } from '../../application/interfaces/ILogger';

export class PostgresUserRepository implements IUserRepository {
  constructor(
    private readonly db: DatabaseConnection,
    private readonly logger: ILogger
  ) {}

  async findByEmail(email: string): Promise<User | null> {
    try {
      const result = await this.db.query(
        'SELECT * FROM users WHERE LOWER(email) = LOWER($1)',
        [email]
      );
      
      if (result.rows.length === 0) {
        return null;
      }
      
      return this.mapToEntity(result.rows[0]);
    } catch (error) {
      this.logger.error('Error finding user by email', error as Error);
      throw new Error('Failed to find user by email');
    }
  }

  async save(user: User): Promise<User> {
    try {
      const result = await this.db.query(
        `INSERT INTO users (id, email, password_hash, created_at, is_active)
         VALUES ($1, $2, $3, $4, $5)
         RETURNING *`,
        [user.id, user.email, user.passwordHash, user.createdAt, user.isActive]
      );
      
      return this.mapToEntity(result.rows[0]);
    } catch (error: any) {
      // Check for unique constraint violation
      if (error.code === '23505') {
        this.logger.warn('Duplicate email constraint violation', {
          email: user.email
        });
        throw new Error('Email already exists');
      }
      
      this.logger.error('Error saving user', error);
      throw new Error('Failed to save user');
    }
  }

  async findById(id: string): Promise<User | null> {
    try {
      const result = await this.db.query(
        'SELECT * FROM users WHERE id = $1',
        [id]
      );
      
      return result.rows.length > 0 ? this.mapToEntity(result.rows[0]) : null;
    } catch (error) {
      this.logger.error('Error finding user by ID', error as Error);
      throw new Error('Failed to find user by ID');
    }
  }

  private mapToEntity(row: any): User {
    return User.reconstitute({
      id: row.id,
      email: row.email,
      passwordHash: row.password_hash,
      createdAt: new Date(row.created_at),
      isActive: row.is_active
    });
  }
}
```

#### `src/infrastructure/database/migrations/001_create_users_table.sql`

```sql
-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Create unique index on email (case-insensitive)
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users(LOWER(email));

-- Create index for active users
CREATE INDEX IF NOT EXISTS idx_users_active ON users(is_active);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger to automatically update updated_at
DROP TRIGGER IF EXISTS update_users_updated_at ON users;
CREATE TRIGGER update_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();
```

#### `src/infrastructure/security/BcryptPasswordHasher.ts`

```typescript
import * as bcrypt from 'bcrypt';
import { IPasswordHasher } from '../../domain/services/IPasswordHasher';

export class BcryptPasswordHasher implements IPasswordHasher {
  private readonly SALT_ROUNDS = 12;

  async hash(plainPassword: string): Promise<string> {
    return await bcrypt.hash(plainPassword, this.SALT_ROUNDS);
  }

  async verify(plainPassword: string, hash: string): Promise<boolean> {
    return