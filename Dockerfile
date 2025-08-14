FROM python:3.12-slim

# Install Java 21 and necessary tools
RUN apt-get update && \
    apt-get install -y openjdk-21-jdk-headless && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set Java environment variables
ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
ENV PATH=$JAVA_HOME/bin:$PATH

# Verify Java installation
RUN java -version

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

COPY build/ ./build/

COPY SkibidiInterpreter/app/skibidi/ ./SkibidiInterpreter/skibidi/

# Compile the Java source code with Java 21
RUN cd SkibidiInterpreter && \
    javac -d . skibidi/*.java && \
    jar cfe skibidi.jar skibidi.Skibidi skibidi/*.class

# Create shell script wrapper for JAR execution
RUN echo '#!/bin/bash\nexport JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64\nexport PATH=$JAVA_HOME/bin:$PATH\njava -jar /app/SkibidiInterpreter/skibidi.jar "$@"' > /app/skibidi_interpreter.sh && \
    chmod +x /app/skibidi_interpreter.sh

EXPOSE 80

ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]