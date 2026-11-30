#include <iostream>
#include <cmath>
#include <cstdlib>
#include <mpi.h>

using namespace std;

//===== Globalus kintamieji ===================================================

int numDP = 5000;               // Vietoviu skaicius (demand points, max 10000)
int numPF = 5;                  // Esanciu objektu skaicius (preexisting facilities)
int numCL = 50;                 // Kandidatu naujiems objektams skaicius (candidate locations)
int numX  = 3;                  // Nauju objektu skaicius

double **demandPoints;          // Geografiniai duomenys
double **distanceMatrix;        // Masyvas atstumu matricai saugoti

int procRank, numProcs;         // Proceso numeris ir procesu skaicius

//===== Funkciju prototipai ===================================================

void loadDemandPoints();
double HaversineDistance(double lat1, double lon1, double lat2, double lon2);
double HaversineDistance(int i, int j);
double evaluateSolution(int* X);
int increaseX(int* X, int index, int maxindex);
void computeDistanceMatrix();
void searchBestSolution(int *bestX, double &bestU);

//=============================================================================

int main(int argc, char **argv) {
	MPI_Init(&argc, &argv);
	MPI_Comm_rank(MPI_COMM_WORLD, &procRank);
	MPI_Comm_size(MPI_COMM_WORLD, &numProcs);

	// Parametrai: flpenum_mpi [numDP] [numCL]
	if (argc > 1) numDP = atoi(argv[1]);
	if (argc > 2) numCL = atoi(argv[2]);

	loadDemandPoints();                 // Kiekvienas procesas duomenis nuskaito pats

	MPI_Barrier(MPI_COMM_WORLD);        // Visi procesai pradeda kartu
	double t_start = MPI_Wtime();

	//----- Atstumu matricos skaiciavimas -------------------------------------
	computeDistanceMatrix();
	MPI_Barrier(MPI_COMM_WORLD);
	double t_matrix = MPI_Wtime();

	//----- Visu galimu sprendiniu perrinkimas --------------------------------
	int *bestX = new int[numX];
	double bestU;
	searchBestSolution(bestX, bestU);
	double t_finish = MPI_Wtime();

	//----- Rezultatu spausdinimas (tik procesas 0) ---------------------------
	if (procRank == 0) {
		cout << "Procesu skaicius: " << numProcs << endl;
		cout << "Matricos skaiciavimo trukme: " << t_matrix - t_start << endl;
		cout << "Sprendinio paieskos trukme: " << t_finish - t_matrix << endl;
		cout << "Algoritmo vykdymo trukme: " << t_finish - t_start << endl;
		cout << "Geriausias sprendinys: ";
		for (int i=0; i<numX; i++) cout << bestX[i] << " ";
		cout << "(" << bestU << " procentai rinkos)" << endl;
	}

	MPI_Finalize();
	return 0;
}

//===== Lygiagretus atstumu matricos skaiciavimas =============================
// Matrica saugoma viename ilgame masyve (eilute po eilutes), o distanceMatrix[i]
// rodo i eilutes i pradzia. Eilutes dalinamos procesams istisiniais blokais.
// Eilute i turi i+1 elementa, todel bloku ribos parenkamos taip, kad kiekvienam
// procesui tektu vienodas elementu kiekis: pirmu b eiluciu darbas ~ b*b/2, todel
// proceso r bloko pradzia = numDP * sqrt(r / numProcs).
// Suskaiciaves savo bloka, kiekvienas procesas ji isiuncia visiems kitiems
// (MPI_Bcast), kad visi turetu pilna matrica paieskai.

void computeDistanceMatrix() {
	long long total = (long long)numDP * (numDP + 1) / 2;
	double *data = new double[total];
	distanceMatrix = new double*[numDP];
	for (int i=0; i<numDP; i++) distanceMatrix[i] = data + (long long)i * (i + 1) / 2;

	int *start = new int[numProcs + 1];
	for (int r=0; r<numProcs; r++) start[r] = (int)(numDP * sqrt((double)r / numProcs));
	start[numProcs] = numDP;

	// Kiekvienas procesas skaiciuoja tik savo eilutes
	for (int i=start[procRank]; i<start[procRank+1]; i++) {
		for (int j=0; j<=i; j++) {
			distanceMatrix[i][j] = HaversineDistance(demandPoints[i][0], demandPoints[i][1], demandPoints[j][0], demandPoints[j][1]);
		}
	}

	// Procesas r isiuncia savo bloka visiems kitiems
	for (int r=0; r<numProcs; r++) {
		long long first = (long long)start[r] * (start[r] + 1) / 2;      // Bloko pradzia masyve
		long long last = (long long)start[r+1] * (start[r+1] + 1) / 2;   // Bloko pabaiga masyve
		MPI_Bcast(data + first, (int)(last - first), MPI_DOUBLE, r, MPI_COMM_WORLD);
	}
	delete[] start;
}

//===== Lygiagreti sprendinio paieska =========================================
// Visi procesai pereina visas kombinacijas su ta pacia increaseX(), bet kiekvienas
// ivertina tik kas numProcs-taja: kombinacija nr. k tenka procesui k % numProcs.
// Kombinaciju generavimas pigus, o brangus evaluateSolution() padalijamas po lygiai.
// Pabaigoje kiekvienas procesas savo geriausia sprendini nusiuncia procesui 0
// (MPI_Gather), kuris is ju isrenka geriausia.

void searchBestSolution(int *bestX, double &bestU) {
	int *X = new int[numX];
	int *localBestX = new int[numX];
	double localBestU = -1;

	for (int i=0; i<numX; i++) X[i] = i;    // Pirma kombinacija [0, 1, 2, ...]
	long long k = 0;                         // Kombinacijos numeris
	do {
		if (k % numProcs == procRank) {
			double u = evaluateSolution(X);
			if (u > localBestU) {
				localBestU = u;
				for (int i=0; i<numX; i++) localBestX[i] = X[i];
			}
		}
		k++;
	} while (increaseX(X, numX-1, numCL));

	// Visu procesu geriausi sprendiniai surenkami procese 0
	double *allU = new double[numProcs];
	int *allX = new int[numProcs * numX];
	MPI_Gather(&localBestU, 1, MPI_DOUBLE, allU, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);
	MPI_Gather(localBestX, numX, MPI_INT, allX, numX, MPI_INT, 0, MPI_COMM_WORLD);

	if (procRank == 0) {
		int best = 0;
		for (int r=1; r<numProcs; r++) {
			if (allU[r] > allU[best]) best = r;
		}
		bestU = allU[best];
		for (int i=0; i<numX; i++) bestX[i] = allX[best * numX + i];
	}

	delete[] X;
	delete[] localBestX;
	delete[] allU;
	delete[] allX;
}

//===== Funkciju implementacijos (siu funkciju LYGIAGRETINTI NEREIKIA) ========

void loadDemandPoints() {
	FILE *f;
	f = fopen("demandPoints.dat", "r");
	demandPoints = new double*[numDP];
	for (int i=0; i<numDP; i++) {
		demandPoints[i] = new double[3];
		fscanf(f, "%lf%lf%lf", &demandPoints[i][0], &demandPoints[i][1], &demandPoints[i][2]);
	}
	fclose(f);
}

//=============================================================================

double HaversineDistance(double lat1, double lon1, double lat2, double lon2) {
	double dlat = fabs(lat1 - lat2);
	double dlon = fabs(lon1 - lon2);
	double aa = pow((sin((double)dlat/(double)2*0.01745)),2) + cos(lat1*0.01745) *
               cos(lat2*0.01745) * pow((sin((double)dlon/(double)2*0.01745)),2);
	double c = 2 * atan2(sqrt(aa), sqrt(1-aa));
	double d = 6371 * c;
	return d;
}

double HaversineDistance(int i, int j) {
	if (i >= j)	return distanceMatrix[i][j];
	else return distanceMatrix[j][i];
}

//=============================================================================

double evaluateSolution(int *X) {
	double U = 0;
    double totalU = 0;
	int bestPF;
	int bestX;
	double d;
	for (int i=0; i<numDP; i++) {
        totalU += demandPoints[i][2];
		bestPF = 1e5;
		for (int j=0; j<numPF; j++) {
			d = HaversineDistance(i, j);
			if (d < bestPF) bestPF = d;
		}
		bestX = 1e5;
		for (int j=0; j<numX; j++) {
			d = HaversineDistance(i, X[j]);
			if (d < bestX) bestX = d;
		}
		if (bestX < bestPF) U += demandPoints[i][2];
		else if (bestX == bestPF) U += 0.3*demandPoints[i][2];
	}
	return U/totalU*100;
}

//=============================================================================

int increaseX(int *X, int index, int maxindex) {
	if (X[index]+1 < maxindex-(numX-index-1)) {
		X[index]++;
	}
	else {
		if ((index == 0) && (X[index]+1 == maxindex-(numX-index-1))) {
			return 0;
		}
		else {
			if (increaseX(X, index-1, maxindex)) X[index] = X[index-1]+1;
			else return 0;
		}
	}
	return 1;
}
