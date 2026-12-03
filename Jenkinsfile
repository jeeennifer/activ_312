pipeline {
  agent any

  stages {
    stage('Build') {
      steps {
        sh 'python3 -m py_compile hola.py app.py zap_scan.py'
      }
    }

    stage('Test') {
      steps {
        sh 'python3 -m unittest discover -v'
      }
    }

    stage('Analyze') {
      steps {
        script {
          def scannerHome = tool 'SonarScanner-DSO'
          withSonarQubeEnv('SonarQube-DSO') {
            sh "${scannerHome}/bin/sonar-scanner"
          }
        }
      }
    }

    stage('Deploy') {
      steps {
        sh '''
          mkdir -p despliegue
          cp app.py hola.py despliegue/
          if [ -f /tmp/flask.pid ]; then kill "$(cat /tmp/flask.pid)" 2>/dev/null || true; sleep 2; fi
          cd despliegue
          JENKINS_NODE_COOKIE=dontKill nohup python3 -m flask --app app run --host=0.0.0.0 --port=5000 > flask.log 2>&1 &
          echo $! > /tmp/flask.pid
          sleep 5
          python3 -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/hello?name=TEST').read().decode())"
        '''
      }
    }

    stage('Security Test') {
      steps {
        dependencyCheck odcInstallation: 'DC-DSO',
          nvdCredentialsId: 'nvd-api-key',
          additionalArguments: '--scan . --format HTML --format XML --enableExperimental'
        dependencyCheckPublisher pattern: 'dependency-check-report.xml'
        timeout(time: 15, unit: 'MINUTES') {
          sh 'python3 zap_scan.py'
        }
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: '*-report.html', allowEmptyArchive: true
    }
    success {
      echo 'PIPELINE COMPLETADO CORRECTAMENTE'
    }
    failure {
      echo 'ERROR EN LA EJECUCION DEL PIPELINE'
    }
  }
}
